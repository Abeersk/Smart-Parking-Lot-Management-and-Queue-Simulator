# Smart Parking Lot Management and Queue Simulator

**Course:** Data Structures — 3rd Semester, BS Computer Science
**Project type:** Group project (4 members)
**Tech stack:** Python 3.11+, CustomTkinter, unittest
**Status:** Phases 1–4 complete — structure, manual data structures, business
logic, tests and the five-page CustomTkinter GUI. Phase 5 polishing remains.

---

## 1. Project Overview

A desktop simulator for a **fixed-capacity parking lot**. A vehicle can be
checked in (parked in a free slot), checked out (fee calculated and slot
freed), or placed in a **waiting queue** when the lot is full. The GUI shows
the slot grid, the waiting queue, live statistics and an activity log.

The project is built around **four manually implemented data structures**:

| Data structure | Role in the system | Why this structure |
| --- | --- | --- |
| **Array** | The parking slot table (fixed capacity) | Capacity is fixed and slots are accessed by index (slot number) |
| **Queue** | The waiting line when the lot is full | First vehicle to arrive is the first one parked (FIFO fairness) |
| **Linked List** | The activity log and parking history (newest entry first) | Both grow at runtime and have no fixed size |
| **Stack** | Undo history for check-ins | The most recent check-in is the first one undone (LIFO) |

> **Course rule:** `list`, `dict`, `set`, `collections.deque` and similar
> built-ins may **not** replace these structures. A plain Python list is used
> only as the raw storage inside `Array` / `Queue`; every operation is written
> by hand. See `AGENTS.md` for the full rules.

---

## 2. Learning Outcomes

By the end of the project each member should be able to:

1. Implement fixed-size arrays, circular queues, singly linked lists and
   stacks from scratch.
2. Explain the time complexity of each operation.
3. Separate data structures, business logic, GUI and tests into modules.
4. Write unit tests with `unittest` and reason about edge cases.
5. Build a small desktop application with CustomTkinter.

---

## 3. System Architecture

```
main.py
  └── parking.gui.app  (CustomTkinter window + event loop)
        │
        ├── parking.services.parking_lot.ParkingLot   <-- all business rules
        │     ├── data_structures.Array        -> parking slots (capacity 20)
        │     ├── data_structures.Queue        -> waiting line (capacity 20)
        │     ├── data_structures.Stack        -> undo history (capacity 50)
        │     ├── services.activity_log        -> LinkedList of log entries
        │     └── services.parking_history     -> LinkedList of completed sessions
        │
        ├── parking.services.billing            -> fee calculation
        ├── parking.models                      -> Vehicle, ParkingSlot, Ticket,
        │                                          ParkingSession, OperationResult
        └── parking.config                      -> capacity, rates, app title
```

**Golden architecture rule:** the GUI never touches a data structure
directly. It calls `ParkingLot` methods and reads snapshots. This keeps the
logic testable without a screen.

---

## 4. Folder Structure

```
group_project/
├── main.py                     # entry point (launches the GUI)
├── requirements.txt            # customtkinter (tests use stdlib unittest)
├── README.md                   # submission/GitHub project documentation
├── VIVA_GUIDE.md               # short viva preparation guide
├── AGENTS.md                   # coding rules for contributors / AI agents
├── PROJECT_PLAN.md             # this file
├── .gitignore
│
├── parking/
│   ├── __init__.py
│   ├── config.py               # capacity, grid size, rates, app constants
│   ├── models.py               # Vehicle, ParkingSlot, Ticket, ParkingSession,
│   │                           # OperationResult
│   │
│   ├── data_structures/
│   │   ├── __init__.py
│   │   ├── array.py            # fixed-size Array
│   │   ├── queue.py            # circular Queue
│   │   ├── linked_list.py      # singly LinkedList + Node
│   │   └── stack.py            # Stack built on top of Array
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── billing.py          # fee rules
│   │   ├── activity_log.py     # LinkedList-backed log
│   │   ├── parking_history.py  # LinkedList-backed completed sessions
│   │   └── parking_lot.py      # core business logic
│   │
│   └── gui/
│       ├── __init__.py
│       ├── theme.py            # colors, fonts, sizes, formatters
│       ├── panels.py           # shared cards, headers, inputs, table helpers
│       ├── dashboard.py        # counters and the colour-coded 4 x 5 grid
│       ├── registration.py     # register, search, check out, undo
│       ├── waiting_queue.py    # FIFO waiting table
│       ├── history.py          # completed sessions, search and delete
│       ├── visualizer.py       # Array, Queue, LinkedList, Stack view
│       └── app.py              # sidebar, pages, status bar, run_app()
│
└── tests/
    ├── __init__.py
    ├── test_smoke.py           # structure checks (pass today)
    ├── test_models.py
    ├── test_array.py
    ├── test_queue.py
    ├── test_linked_list.py
    ├── test_stack.py
    ├── test_activity_log.py
    ├── test_history.py
    ├── test_billing.py
    ├── test_parking_lot.py
    └── test_gui.py
```

---

## 5. Data Structure Designs

### 5.1 Array — `parking/data_structures/array.py`

Fixed capacity chosen at creation; cells are `None` when empty.

| Operation | Behaviour | Complexity |
| --- | --- | --- |
| `get(i)` / `set(i, value)` | read / write a cell, `IndexError` if out of range | O(1) |
| `first_empty_index()` | first `None` cell, `-1` if full | O(n) |
| `count_filled()` | number of non-`None` cells | O(n) |
| `clear(i)` | set one cell back to `None` | O(1) |
| `to_list()` | copy of all cells (for display/tests) | O(n) |

Used by `ParkingLot` as the slot table: index `0` is slot **1**, so the slot
number is always `index + 1`.

### 5.2 Queue — `parking/data_structures/queue.py`

Circular buffer over a fixed-size list (no `deque`):

```
enqueue: buffer[tail] = item;  tail = (tail + 1) % capacity;  count += 1
dequeue: item = buffer[head]; buffer[head] = None;
         head = (head + 1) % capacity;  count -= 1
```

| Operation | Behaviour | Complexity |
| --- | --- | --- |
| `enqueue(item)` | add at the back, `OverflowError` if full | O(1) |
| `dequeue()` | remove from the front, `IndexError` if empty | O(1) |
| `peek()` | look at the front without removing | O(1) |
| `size()` / `is_empty()` / `is_full()` | state checks | O(1) |
| `remove(item)` | extra operation: delete one queued item, keeping order (used by undo) | O(n) |
| `to_list()` | front-to-back copy for the GUI | O(n) |

### 5.3 Linked List — `parking/data_structures/linked_list.py`

Singly linked list with `head`, `tail` and a size counter. The **tail pointer**
makes `append` O(1) instead of O(n); the counter makes `size` O(1).

| Operation | Behaviour | Complexity |
| --- | --- | --- |
| `prepend(value)` | insert at the head (newest log entry first) | O(1) |
| `append(value)` | insert at the tail using the tail pointer | O(1) |
| `find(value)` | return the node or `None` | O(n) |
| `remove(value)` | delete first matching node, `True`/`False` | O(n) |
| `size()` | return the stored node count | O(1) |
| `to_list()` / `__iter__` | traverse for display/tests | O(n) |

Used by `ActivityLog` (activity lines) and `ParkingHistory` (completed
sessions), both newest first.

### 5.4 Stack — `parking/data_structures/stack.py`

Composition demo: the stack **wraps an `Array`** with a `top` counter.

| Operation | Behaviour | Complexity |
| --- | --- | --- |
| `push(item)` | add on top, `OverflowError` if full | O(1) |
| `pop()` | remove and return top, `IndexError` if empty | O(1) |
| `peek()` | read top without removing | O(1) |
| `size()` / `is_empty()` / `is_full()` | state checks | O(1) |

Used by `ParkingLot` to remember check-ins so the last one can be undone.

---

## 6. Functional Requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-01 | The lot has a fixed capacity of 20 slots (4 × 5 grid). | Must |
| FR-02 | Check in a vehicle with a plate number and vehicle type. | Must |
| FR-03 | Reject an empty, invalid or already-parked plate. | Must |
| FR-04 | When the lot is full, add the vehicle to the waiting queue. | Must |
| FR-05 | When a slot is freed, automatically park the first waiting vehicle. | Must |
| FR-06 | Check out a vehicle by plate, calculate the fee and save the session in history. | Must |
| FR-07 | Allow a manual "minutes parked" value for demos. | Must |
| FR-08 | Undo the most recent registration (parked or queued) with a Stack. | Must |
| FR-09 | Show every slot as free / occupied with plate number. | Must |
| FR-10 | Show the waiting queue in FIFO order. | Must |
| FR-11 | Show an activity log, newest entry first. | Must |
| FR-12 | Show stats: occupied, free, waiting, revenue, total check-ins. | Must |
| FR-13 | Reset the whole simulator. | Should |
| FR-14 | Show clear success / error messages for every action. | Must |
| FR-15 | Run without a database or network connection. | Must |
| FR-16 | Search, traverse and delete completed sessions in the history list. | Must |

---

## 7. Business Rules

1. **Capacity** — 20 slots, numbered 1–20, drawn as 4 rows × 5 columns.
2. **Vehicle types and rates** (`parking/config.py`):

   | Type | Rate per hour |
   | --- | --- |
   | Bike | Rs. 20 |
   | Car | Rs. 50 |
   | Truck | Rs. 80 |

3. **Plate validation** — trimmed, converted to uppercase, 2–12 characters,
   letters/digits/dashes only. No two *active* vehicles may share a plate.
4. **Fee** — `ceil(minutes / 60) × rate`, with a minimum of 1 hour.
   Example: 61 minutes in a car = 2 × 50 = Rs. 100.
5. **Queue limit** — 20 waiting vehicles. If the lot and the queue are both
   full, the check-in is rejected with a clear message.
6. **Promotion invariant** — whenever a slot is free and the queue is not
   empty, the front waiting vehicle is parked immediately. This applies after
   checkout, after undo, and after any manual slot release. A promoted vehicle
   keeps its original entry time, so waiting time counts toward the session.
7. **Undo** — the stack stores every successful registration, parked or
   queued. `undo_last_check_in()` cancels the most recent registration that is
   still active: it frees the slot or removes the vehicle from the waiting
   queue. The vehicle is **not** returned to the queue. Exits are never undone:
   an entry whose vehicle has already left is reported as outdated and
   discarded without changing any state. Because undo always pops the top
   entry, pressing it again can reach an older still-valid registration. If an
   undo frees a slot, rule 6 applies again. The stack remembers up to
   `config.UNDO_CAPACITY` (50) registrations; when it is full on a new check-in,
   outdated entries are removed first so recent active entries stay undoable.
8. **Time** — real clock (`datetime.now()`) for normal use; the checkout form
   accepts an optional minutes value for fast demos. Tests inject a fake clock.
9. **Persistence** — none. All data lives in memory and disappears on exit.
10. **Currency** — `config.CURRENCY` (default `Rs.`) so it is easy to change.
11. **History** — every checkout stores one `ParkingSession` in a LinkedList,
    newest first, with plate, type, slot, entry time, exit time and fee.
    Records can be searched by plate, traversed and deleted. Deleting a record
    is record keeping only: revenue and live counters do not change.

---

## 8. GUI Design

Single window, dark theme: a fixed sidebar on the left, the active page on the
right, and a status bar along the bottom.

```
┌────────────────┬─────────────────────────────────────────────────────┐
│  P SmartPark   │  Dashboard                                          │
│                │  Live overview of the parking lot and queue.        │
│  ▦ Dashboard   │                                                     │
│  🚗 Vehicles    │  [ Total 20 ] [ Occupied 7 ] [ Free 13 ] [ Wait 2 ] │
│  ⏳ Queue       │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐       │
│  🕘 History     │  │ 01   │ │ 02   │ │ 03   │ │ 04   │ │ 05   │  ...  │
│  ▤ Structures  │  │ ABC  │ │ FREE │ │ XYZ  │ │ FREE │ │ QRS  │       │
│                │  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘       │
│                │                                                     │
├────────────────┴─────────────────────────────────────────────────────┤
│ ✓ ABC-123 checked out from slot 1. Fee: Rs. 100. QRS-456 promoted.   │
└──────────────────────────────────────────────────────────────────────┘
```

The five pages:

1. **Dashboard** — total, occupied, available and waiting counters, the 4 × 5
   colour-coded slot grid and a session summary (revenue, check-ins/outs,
   history size).
2. **Vehicle Registration** — registration form (plate + type), search,
   check out with optional demo minutes, and Undo Last Registration.
3. **Waiting Queue** — the FIFO line with position, plate, type and entry
   time; positions update automatically after every action.
4. **Parking History** — completed sessions newest first, search by plate,
   Show all and per-row Delete.
5. **Data Structures** — Array cells with their raw `None`/plate values, the
   Queue front to back, the LinkedList head → tail, the Stack top to bottom
   (marking outdated entries) and the eight most recent log lines.

Rules:

* Pages only call `ParkingLot` methods and render plain snapshots; no parking
  rules and no data structure calls live in `parking/gui/`.
* `ParkingApp.handle_result()` shows `result.message` in the status bar and
  calls `refresh()`. Every page then re-reads its snapshot, so no widget keeps
  its own copy of the data.
* Colors: green = free/success, red = occupied/error, amber = waiting, blue =
  accent, grey = muted text and empty states.
* Fonts: Segoe UI for the interface and Consolas for the activity log; icons
  are simple glyphs/emoji that ship with Windows and Linux desktops.
* Long tables scroll inside their card; the window has a sensible minimum size
  so the layout stays usable when resized.

---

## 9. Development Phases

### Phase 1 — Structure and plan (complete)

- [x] Folder layout, empty modules with documented APIs
- [x] `requirements.txt`, `.gitignore`
- [x] `AGENTS.md`, `PROJECT_PLAN.md`, `README.md`
- [x] `config.py`, `models.py`, theme constants
- [x] Smoke tests that pass today
- **Acceptance:** `python -m unittest discover -v` passes; `python main.py` prints the status.

### Phase 2 — Data structures (complete)

- [x] `Vehicle` model with registration number, type and entry time
- [x] `Array` with bounds checking and helpers
- [x] Circular `Queue`
- [x] Singly `LinkedList` + `Node` with tail pointer and size counter
- [x] `Stack` built on `Array`
- [x] Full `unittest` tests for all four structures and the models
- **Acceptance:** all data-structure tests pass with `unittest`; no
  `collections` imports anywhere.

### Phase 3 — Models and business logic (complete)

- [x] `billing.calculate_fee()` and `format_money()`
- [x] `ActivityLog` on top of `LinkedList`
- [x] `ParkingHistory` (completed sessions, search, traverse, delete)
- [x] `ParkingLot`: check-in, queueing, promotion, checkout, undo, search,
      history, stats, reset
- [x] `tests/test_billing.py`, `tests/test_activity_log.py`,
      `tests/test_history.py`, `tests/test_parking_lot.py`
- **Acceptance:** service tests pass with `unittest`; the service runs without
  importing CustomTkinter; undo never reverses an exit.

### Phase 4 — GUI (complete)

- [x] `theme.py` palette, fonts, spacing and formatters
- [x] `panels.py` shared cards, headers, inputs and table helpers
- [x] Dashboard with counters and the colour-coded 4 × 5 slot grid
- [x] Vehicle Registration: register, search, check out, undo
- [x] Waiting Queue, Parking History and Data Structures Visualizer pages
- [x] `ParkingApp` sidebar navigation, status bar and automatic `refresh()`
- [x] `main.py` launches `run_app()`
- [x] `tests/test_gui.py` for the theme helpers, page wiring and hidden-window
      Dashboard/Queue/History/Visualizer synchronization
- **Acceptance:** 117 `unittest` tests pass; the five pages render and every
  action refreshes all pages; the manual checklist in section 10 passes.

### Phase 5 — Integration and polish (target: days 15–16)

- [ ] Full manual test run + bug fixes
- [ ] README with screenshots and run instructions
- [ ] Code review, docstrings, remove dead code
- [ ] Presentation slides and 5-minute demo rehearsal
- **Acceptance:** fresh clone → install → run → demo works with no errors.

---

## 10. Testing Plan

**Automated (`unittest`):**

| File | Focus | Test methods |
| --- | --- | --- |
| `test_smoke.py` | config, imports, dependency direction, no collections in structures | 7 |
| `test_array.py` | bounds, empty/full, iteration | 12 |
| `test_queue.py` | FIFO, wrap-around, overflow/underflow, remove | 14 |
| `test_linked_list.py` | append/prepend/remove/find/iterate | 11 |
| `test_stack.py` | LIFO, overflow/underflow, composition | 10 |
| `test_models.py` | Vehicle fields, default entry time, OperationResult | 4 |
| `test_activity_log.py` | newest first, limit, clear | 4 |
| `test_history.py` | add, newest first, find, remove, clear | 6 |
| `test_billing.py` | rounding, minimum hour, bad input | 5 |
| `test_parking_lot.py` | parking, duplicates, queue, promotion, checkout, undo, history, stats, reset, all four structures used | 37 |
| `test_gui.py` | formatters, imports, five-page navigation, no data-structure use, hidden-window page synchronization | 7 |

Commands:

```bash
python -m unittest discover -v              # run everything
python -m unittest tests.test_queue -v      # one module
```

**Manual GUI checklist:**

1. Empty lot shows 20 free slots and zero stats.
2. Park a car → slot turns red with plate and type, stats update.
3. Park a duplicate plate → red error message, nothing changes.
4. Fill all 20 slots → next vehicle joins the waiting queue.
5. Check out a vehicle → slot frees, fee message appears, first waiting
   vehicle is parked automatically.
6. Check out with a manual minutes value → fee matches the rate table.
7. Undo the last check-in → slot frees and the log records the undo.
8. Undo after that vehicle checked out → "already exited" message, no state
   changes.
9. Search a parked plate, a queued plate and an unknown plate → the status
   bar reports parked, waiting or not found.
10. History search and delete → the table updates, revenue does not change.
11. Data Structures page → the Array, Queue, LinkedList and Stack show the
    same vehicles as the other pages.
12. Resize the window and switch pages → layout stays usable.

---

## 11. Team Roles and Workflow

| Member | Main responsibility | Backup |
| --- | --- | --- |
| Member A | Array + Queue + their tests | GUI panels |
| Member B | Linked List + Stack + their tests | Business logic |
| Member C | `ParkingLot`, billing, activity log + tests | Docs |
| Member D | GUI, theme, wiring, `main.py` | Integration |

**Git workflow**

- Branches: `feature/data-structures`, `feature/services`, `feature/gui`,
  `docs/*`.
- Commit style: `feat: add circular queue`, `test: cover queue wrap-around`,
  `fix: prevent duplicate plates`.
- No direct pushes to `main`; one review before merging.
- Weekly 30-minute sync: demo what works, list blockers, update the checkboxes
  in section 9.

**Definition of done for any task**

- Code runs on Python 3.11+ with only the packages in `requirements.txt`.
- New logic has tests; the whole suite passes.
- Public functions/classes have a short docstring.
- No unused imports, no debugging `print()` left in the GUI.
- `PROJECT_PLAN.md` checkboxes updated.

---

## 12. Risks and Mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| GUI work starts before logic is stable | Rework, blocked demo | Phases 2–3 must be green before Phase 4 |
| Team member unavailable | Delayed phase | Every area has a backup owner |
| Over-engineering (database, login, web) | Wasted time | Section 14 out-of-scope list |
| CustomTkinter version differences | Widget errors | Pin version in `requirements.txt` |
| Undo rules become confusing | Demo bugs | Fixed rules in section 7.7, covered by tests |
| Merging conflicts in `panels.py` | Lost work | Small commits, one owner per file |

---

## 13. Demo Script (Viva, ~5 minutes)

1. Show the empty lot and explain the four data structures on screen.
2. Park three different vehicle types; point out slot numbers.
3. Try a duplicate plate → show validation.
4. Fill the lot quickly (script or repeated entry) → show the queue.
5. Check out one vehicle → show the fee and automatic promotion from the queue.
6. Check out with manual minutes → show fee rounding.
7. Press Undo → explain the Stack; open Data Structures to show the top entry.
8. Show the Recent operations list and the history LinkedList.
9. Open Parking History, search by plate and delete a record.
10. Run `python -m unittest discover -v` to prove the suite passes.
11. Answer complexity questions using the tables in section 5.

---

## 14. Out of Scope

- Databases, file persistence, user accounts, online payments, web/mobile UI.
- Multi-floor lots, reservations, license-plate cameras.
- Third-party UI frameworks beyond CustomTkinter.

**Stretch goals (only after Phase 5):** printable receipt, JSON save/load,
multiple floors, animated slot updates.

---

## 15. Change Log

| Date | Phase | Change |
| --- | --- | --- |
| 2026-12-15 | 1 | Initial structure, docs, config, models, stubs, smoke tests |
| 2026-12-15 | 2 | Array, circular Queue, LinkedList with tail, Stack on Array, Vehicle model, 66 tests |
| 2026-12-15 | 3 | Billing, activity log, parking history, full ParkingLot rules and undo, 131 tests |
| 2026-12-15 | 4 | Five-page CustomTkinter GUI with sidebar, live refresh, visualizer and GUI tests, 152 tests |
| 2026-12-16 | 4 review | Migrated all tests to stdlib `unittest`; fixed full undo-stack overflow by pruning outdated entries; clearer empty-plate message; hidden-window GUI sync test; 117 unittest methods |
| 2026-12-16 | 5 prep | Submission README with project metadata, workflow, complexity tables and team responsibilities; added `VIVA_GUIDE.md`; verified dependencies, imports, tests and startup path; removed caches |

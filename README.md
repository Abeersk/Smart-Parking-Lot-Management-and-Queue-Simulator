# Smart Parking Lot Management and Queue Simulator

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter%205.2.2-blue)
![Tests](https://img.shields.io/badge/Tests-117%20passing-brightgreen)
![Storage](https://img.shields.io/badge/Storage-in--memory-orange)

A desktop parking-lot simulator built with Python and CustomTkinter around
**four hand-written data structures**: a fixed-size `Array`, a circular `Queue`,
a singly `LinkedList`, and a `Stack` built on the array. The application
manages vehicle check-in, waiting-line queueing, slot allocation, fee
calculation, parking history, activity logging, and undo.

| | |
| --- | --- |
| **University** | Hyderabad Institute for Technology and Management Sciences |
| **Course** | Data Structures — 3rd Semester, BS Computer Science |
| **Instructor** | Syed Mohid Hassan |
| **Team** | Fusion Four |
| **Project** | Smart Parking Lot Management and Queue Simulator |

### Team Members

| Name | Student ID |
| --- | --- |
| Muhammad Abeer | 25bscs109 |
| Muhammad Shariq | 25bscs146 |
| Abdul Sami KK | 25bscs114 |
| Ahmed Haneen | 25bscs154 |

---

## Overview

Parking areas with a fixed number of spaces need a fair and predictable way to
assign slots, handle overflow vehicles, calculate charges, and keep a reliable
record of completed stays. This project simulates that process in a single
desktop application with a live dashboard and a data-structure visualizer.

The system has **20 parking slots** arranged as a **4 × 5 grid**. A vehicle is
parked in the first free slot when space is available; when the lot is full it
joins a **FIFO waiting queue** (capacity 20). When a slot becomes free, the
vehicle at the front of the queue is promoted automatically and keeps its
original arrival time. Every successful registration is remembered by an undo
stack, and every completed stay is stored newest-first in a linked-list
history.

## Problem Statement

Manual parking management is slow and error-prone. Attendants have to find a
free space, remember arrival order when the lot fills, prevent duplicate
entries, calculate charges correctly, and keep records of vehicles that have
left. A simple parking program can demonstrate these operations, but many
implementations rely entirely on built-in containers and hide how the
underlying data structures work.

This project addresses both problems:

1. It provides a practical parking-lot simulator with validation, queueing,
   billing, history, and undo.
2. It implements the core storage and scheduling structures manually so that
   their operations and time complexities are visible, testable, and
   explainable during the viva.

## Objectives

- Implement `Array`, circular `Queue`, singly `LinkedList`, and `Stack`
  manually using beginner-friendly Python.
- Use each structure for a real task in the application:
  - `Array` → fixed parking-slot table
  - `Queue` → FIFO waiting line
  - `LinkedList` → parking history and activity log
  - `Stack` → registration undo history
- Enforce parking rules: fixed capacity, first-free-slot allocation, duplicate
  plate rejection, queue promotion, fee calculation, and safe undo.
- Provide a clear five-page CustomTkinter GUI that refreshes from service
  snapshots after every action.
- Verify correctness with a `unittest` suite covering data structures,
  business rules, and GUI synchronization.
- Keep the design modular, readable, and easy to demonstrate.

---

## Main Features

- **Vehicle registration** — plate number and vehicle type validation
  (`Bike`, `Car`, `Truck`).
- **First-free-slot allocation** — slots 1–20 managed in a fixed-size array.
- **Waiting queue** — FIFO queueing when the lot is full, with maximum 20
  waiting vehicles.
- **Automatic promotion** — the front waiting vehicle moves into a freed slot
  after checkout or undo.
- **Vehicle search** — locate a vehicle whether it is parked or waiting.
- **Checkout and billing** — fee = `ceil(minutes / 60) × hourly rate`, minimum
  one hour; rates are Rs. 20 for Bike, Rs. 50 for Car, and Rs. 80 for Truck.
- **Manual demo minutes** — optional stay length for demonstrating fee
  rounding.
- **Parking history** — completed sessions stored newest-first with entry
  time, exit time, slot, and fee; searchable and deletable.
- **Activity log** — timestamped newest-first record of operations.
- **Safe undo** — cancels the most recent active registration (parked or
  queued); completed exits are never undone, and outdated entries are
  discarded safely.
- **Live dashboard** — occupied/free/waiting counters, colour-coded 4 × 5 slot
  grid, revenue, check-ins, check-outs, and history count.
- **Data-structure visualizer** — shows the raw array cells, queue contents,
  linked-list history nodes, undo stack entries (including outdated entries),
  and recent operations.
- **Persistent layout discipline** — GUI pages only call `ParkingLot` methods
  and render snapshots; they do not contain parking rules or data-structure
  code.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Language | Python 3.11+ (tested on Python 3.14.2) |
| Desktop GUI | CustomTkinter 5.2.2 |
| Data structures | Hand-written `Array`, `Queue`, `LinkedList`, `Stack` |
| Business logic | Python services in `parking/services/` |
| Testing | Standard-library `unittest` (117 tests) |
| Persistence | None — in-memory only, by design |
| Version control | Git / GitHub |

No database, web server, login system, background threads, or third-party
data-structure libraries are used.

---

## Screenshots

The screenshots below were captured from the running application using demo
data (a full 20-slot lot, two vehicles in the waiting queue, and three
completed parking sessions).

### Dashboard

![Dashboard showing occupied slots, counters, and revenue](screenshots/dashboard.png)

### Vehicle Registration

![Vehicle registration, search, checkout, and undo page](screenshots/registration.png)

### Waiting Queue

![FIFO waiting queue with two waiting vehicles](screenshots/waiting-queue.png)

### Parking History

![Completed parking sessions with entry, exit, and fee details](screenshots/parking-history.png)

### Data Structures Visualizer

![Live Array, Queue, LinkedList, and Stack visualization](screenshots/data-structures.png)

---

## System Workflow

```text
                         +----------------------+
                         |   Vehicle arrives    |
                         +----------+-----------+
                                    |
                                    v
                    +-------------------------------+
                    | Validate plate, type and      |
                    | reject duplicate active plate |
                    +--------------+----------------+
                                   |
                     +-------------+-------------+
                     |                           |
              free slot exists?             lot is full
                     |                           |
                     v                           v
          +----------------------+     +----------------------+
          | Park in first free   |     | Queue FIFO if queue  |
          | Array slot (O(n))    |     | has room (O(1))      |
          +----------+-----------+     +----------+-----------+
                     |                           |
                     +-------------+-------------+
                                   |
                                   v
                     Push registration on undo Stack
                                   |
                                   v
                     +-------------------------------+
                     | Dashboard / Queue / Visualizer|
                     | refresh from snapshots        |
                     +-------------------------------+

Checkout:
  Find parked vehicle -> calculate fee -> free Array slot
  -> save ParkingSession in LinkedList history (newest first)
  -> promote front waiting vehicle (Queue -> Array) if queue non-empty

Undo:
  Pop top Stack entry
    -> still parked?  free slot, decrement check-ins, promote queue
    -> still waiting? remove from Queue, decrement check-ins
    -> already left?  reject as outdated and discard entry

History:
  Search/traverse/delete records in LinkedList; deleting a record never
  changes revenue or live occupancy.
```

### End-to-End Example

1. A car `ABC-123` arrives at 10:00. It is validated and parked in slot 1.
2. Slots fill up. The next vehicle `XYZ-789` goes to waiting position 1.
3. `ABC-123` checks out after 61 minutes. The fee is Rs. 100
   (`2 hours × Rs. 50`), and a `ParkingSession` is added to history.
4. `XYZ-789` is promoted from the front of the queue to slot 1. Its original
   entry time is retained, so waiting time contributes to its stay.
5. Pressing undo later either cancels an active vehicle or reports that an
   exited vehicle is outdated without changing any state.

---

## Project Structure

```text
group_project/
├── main.py                       # Application entry point
├── requirements.txt              # External dependency: CustomTkinter
├── README.md                     # Project documentation
├── VIVA_GUIDE.md                 # Short viva preparation guide
├── PROJECT_PLAN.md               # Design, rules, phase checklist, changelog
├── AGENTS.md                     # Contributor conventions
├── .gitignore
│
├── parking/
│   ├── __init__.py
│   ├── config.py                 # Capacity, rates, currency, window constants
│   ├── models.py                 # Vehicle, ParkingSlot, Ticket, ParkingSession,
│   │                             # OperationResult
│   ├── data_structures/
│   │   ├── array.py              # Fixed-size Array
│   │   ├── queue.py              # Circular Queue (+ remove extension for undo)
│   │   ├── linked_list.py        # Singly LinkedList + Node
│   │   └── stack.py              # Stack composed on top of Array
│   ├── services/
│   │   ├── billing.py            # Fee calculation and currency formatting
│   │   ├── activity_log.py       # LinkedList-backed newest-first log
│   │   ├── parking_history.py    # LinkedList-backed completed sessions
│   │   └── parking_lot.py        # Core business rules and snapshots
│   └── gui/
│       ├── theme.py              # Colours, fonts, spacing, formatters
│       ├── panels.py             # Shared cards, headers, inputs, table helpers
│       ├── dashboard.py          # Counters and 4 × 5 colour-coded grid
│       ├── registration.py       # Register, search, checkout, undo
│       ├── waiting_queue.py      # FIFO waiting table
│       ├── history.py            # Completed sessions, search, delete
│       ├── visualizer.py         # Array, Queue, LinkedList, Stack view
│       └── app.py                # Sidebar, five pages, status bar, run_app()
│
└── tests/
    ├── __init__.py
    ├── test_smoke.py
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

### Architecture Rules

- Dependency direction: `gui → services → data_structures`; services also use
  `models` and `config`.
- Data structures never import services or GUI modules.
- A plain Python `list` is used only as raw storage inside `Array` and the
  circular `Queue` buffer; all bounds checks, indexing arithmetic, traversal,
  and updates are written manually.
- The GUI never manipulates a data structure directly. It calls `ParkingLot`
  methods and re-reads snapshots through `refresh()` after every action.

---

## Data Structures, Operations, and Time Complexity

Let `n` be the number of stored items or the fixed capacity as appropriate.

### 1. Array — Parking Slots (`parking/data_structures/array.py`)

A fixed-capacity array whose empty cells contain `None`. Index `0` represents
slot 1, index `1` represents slot 2, and so on.

| Operation | Behaviour | Time |
| --- | --- | --- |
| `Array(capacity)` | Allocate fixed storage; raises `ValueError` if capacity ≤ 0 | O(capacity) |
| `get(i)` / `set(i, value)` / `clear(i)` | Read/write/empty a cell; raises `IndexError` if out of bounds | O(1) |
| `first_empty_index()` | First `None` cell, or `-1` when full | O(n) |
| `count_filled()` | Count non-`None` cells | O(n) |
| `is_empty()` / `is_full()` | Check occupancy | O(n) |
| `to_list()` / `filled_items()` / iteration | Copy or traverse cells | O(n) |
| `capacity()` | Fixed capacity | O(1) |

**Practical use:** `ParkingLot` stores the parking slots in this `Array`.
Check-in calls `first_empty_index()` to allocate the lowest-numbered free
slot, and checkout/undo call `clear(index)` to release a space.

### 2. Circular Queue — Waiting Line (`parking/data_structures/queue.py`)

A fixed-capacity circular buffer with `head`, `tail`, and `count` counters.
Both indexes wrap around using modulo arithmetic, so removing the front item
does not shift the remaining items.

| Operation | Behaviour | Time |
| --- | --- | --- |
| `Queue(capacity)` | Allocate circular buffer; raises `ValueError` if capacity ≤ 0 | O(capacity) |
| `enqueue(item)` | Insert at the back; raises `OverflowError` if full | O(1) |
| `dequeue()` | Remove and return the front; raises `IndexError` if empty | O(1) |
| `peek()` | Return the front without removing it (`None` if empty) | O(1) |
| `size()` / `is_empty()` / `is_full()` / `capacity()` | State checks | O(1) |
| `to_list()` / iteration | Front-to-back copy or traversal | O(n) |
| `remove(item)` | Extra operation: remove the first matching item while keeping FIFO order; returns `True`/`False` | O(n) |
| `clear()` | Reset buffer and counters | O(capacity) |

**Practical use:** `ParkingLot._waiting` is a `Queue` of capacity 20. When the
lot is full, new vehicles join the back. When a slot becomes free, `dequeue()`
takes the front vehicle for promotion. `remove()` is used only when undo
cancels a vehicle that is still waiting.

### 3. Singly Linked List — History and Activity Log (`parking/data_structures/linked_list.py`)

A singly linked list of `Node` objects with `head`, `tail`, and size counter.
The tail pointer makes `append` O(1), and the counter makes `size` O(1).

| Operation | Behaviour | Time |
| --- | --- | --- |
| `LinkedList()` | Create an empty list (`head = tail = None`, size 0) | O(1) |
| `prepend(value)` | Insert at the head | O(1) |
| `append(value)` | Insert at the tail using the tail pointer | O(1) |
| `find(value)` | Return the first matching node or `None` | O(n) |
| `remove(value)` | Remove the first matching node; returns `True`/`False` | O(n) |
| `size()` / `is_empty()` / `__len__()` / `clear()` | State operations | O(1) |
| `to_list()` / iteration | Traverse from head to tail | O(n) |

**Practical use:** `ParkingHistory` stores completed `ParkingSession`
records at the head, so the newest session is always first and insertion is
O(1). `ActivityLog` similarly prepends timestamped activity lines. Searching
and deleting walk the linked list in O(n).

### 4. Stack — Undo History (`parking/data_structures/stack.py`)

A fixed-capacity LIFO stack built on top of our own `Array` with a `top`
counter.

| Operation | Behaviour | Time |
| --- | --- | --- |
| `Stack(capacity)` | Create backing `Array(capacity)`; validates capacity | O(capacity) |
| `push(item)` | Add on top; raises `OverflowError` if full | O(1) |
| `pop()` | Remove and return the top; raises `IndexError` if empty | O(1) |
| `peek()` | Read the top without removing it (`None` if empty) | O(1) |
| `size()` / `is_empty()` / `is_full()` / `capacity()` | State checks | O(1) |
| `clear()` / `to_list()` / iteration | Remove, copy, or iterate items | O(n) |

**Practical use:** Every successful registration (parked or queued) pushes
its `Vehicle` onto the undo stack. `undo_last_check_in()` pops the most recent
entry and cancels that vehicle if it is still active. The stack capacity is
`config.UNDO_CAPACITY = 50`; when full on a new check-in, outdated entries are
pruned first so recent active registrations remain undoable.

### Application-Level Operations

| Operation | Typical Time | Notes |
| --- | --- | --- |
| `check_in(plate, type)` | O(n) | Duplicate scan, first empty slot, queue insertion; full-stack pruning is bounded by 50 entries |
| `check_out(plate, minutes)` | O(n) | Find parked ticket, save session via O(1) prepend, promote queue in O(1) |
| `search(plate)` | O(n) | Scans parked slots then waiting queue |
| `undo_last_check_in()` | O(n) | Pops in O(1), then locates the exact vehicle object in slots/queue |
| `find_history(plate)` / history delete | O(n) | Linked-list traversal; deletion is record-only |
| `calculate_fee(type, minutes)` | O(1) | Ceiling rounding with one-hour minimum |
| `ActivityLog.add(message)` | O(1) | Prepends timestamped entry to linked list |

---

## Installation and Execution

### Prerequisites

- Python **3.11 or newer** (project verified with Python 3.14.2)
- `pip`
- A desktop environment with Tk support (for the CustomTkinter window)

### Windows (PowerShell)

```powershell
git clone <repository-url>
cd group_project

python -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python main.py
```

If `python` is not on PATH, use `py -m venv .venv` and `py main.py`.

### Linux / macOS

```bash
git clone <repository-url>
cd group_project

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python main.py
```

The only third-party package in `requirements.txt` is
`customtkinter==5.2.2`. The test suite uses only the Python standard library.

### First Run Checklist

1. The window title reads **Smart Parking Lot Management and Queue Simulator**.
2. **Dashboard** shows 20 free slots and zero counters.
3. Open **Vehicle Registration**, register a vehicle such as `ABC-123` (Car),
   and confirm slot 1 turns occupied.
4. Open **Data Structures** and confirm the same vehicle appears in the Array
   and Stack cards.

---

## Testing Instructions

Run all tests from the project root so the `parking` package is importable:

```powershell
python -m unittest discover -v
```

Useful targeted commands:

```powershell
python -m unittest tests.test_array -v
python -m unittest tests.test_queue -v
python -m unittest tests.test_parking_lot -v
python -m unittest tests.test_gui -v
```

Optional syntax/import check:

```powershell
python -m compileall -q main.py parking tests
```

### Test Suite Summary

The suite contains **117 `unittest` test methods**; several use `subTest` to
check multiple parameter values.

| Test file | Focus | Test methods |
| --- | --- | --- |
| `test_smoke.py` | Config, module imports, dependency direction, no `collections` in structures | 7 |
| `test_array.py` | Bounds, empty/full states, iteration, copy safety | 12 |
| `test_queue.py` | FIFO, wrap-around, overflow/underflow, `remove` | 14 |
| `test_linked_list.py` | Prepend/append, find, remove head/tail, clear | 11 |
| `test_stack.py` | LIFO, overflow/underflow, backing-array composition | 10 |
| `test_models.py` | Vehicle fields, default entry time, `OperationResult` | 4 |
| `test_activity_log.py` | Newest-first entries, limit, clear | 4 |
| `test_history.py` | Newest-first history, search, remove, clear | 6 |
| `test_billing.py` | Hour rounding, minimum charge, bad input | 5 |
| `test_parking_lot.py` | Check-in, duplicates, queue, promotion, checkout, undo, history, stats, reset, structure usage | 37 |
| `test_gui.py` | Formatters, imports, five-page navigation, no direct data-structure use, hidden-window synchronization | 7 |
| **Total** | | **117** |

The GUI integration test creates a hidden Tk window only; it skips itself
automatically when no display is available. For manual GUI verification, run
`python main.py` and follow the checklist in `PROJECT_PLAN.md` section 10.

Tested environment: Python 3.14.2 on Windows, CustomTkinter 5.2.2 — all 117
tests pass.

## Project Limitations

- **Single fixed lot:** 20 slots on one level; the layout is fixed at 4 × 5.
- **Bounded waiting line:** at most 20 vehicles can wait; when both the lot
  and queue are full, new registrations are rejected with a message.
- **In-memory only:** no database or file persistence; all data is lost when
  the application closes.
- **No user accounts or payments:** the system is a simulation/teaching tool,
  not a production parking service.
- **Undo is limited:** the undo stack remembers up to 50 registrations, exits
  can never be undone, and an outdated undo entry is discarded when popped.
- **Waiting vehicles cannot be checked out:** they must first be promoted
  into a slot.
- **History deletion is record-only:** deleting a completed session does not
  reduce revenue or change live occupancy, by design.
- **Desktop only:** requires a graphical display with Tk support; there is no
  web or mobile interface.
- **Manual minutes are demo-only:** checkout normally uses the system clock,
  while the optional minutes field is intended for fast fee demonstrations.

---

## Group Member Responsibilities (According to the Proposal)

| Member | Student ID | Primary Responsibilities | Supporting Role |
| --- | --- | --- | --- |
| **Muhammad Abeer** | 25bscs109 | Manual `Array` and circular `Queue` implementation; unit tests for both structures | Shared GUI panels and presentation support |
| **Muhammad Shariq** | 25bscs146 | Manual singly `LinkedList` and `Stack` (built on `Array`); unit tests for both structures | Business-logic support and code review |
| **Abdul Sami KK** | 25bscs114 | `ParkingLot` core rules, `billing.py`, `ActivityLog`, `ParkingHistory`; service tests | Documentation and project-plan maintenance |
| **Ahmed Haneen** | 25bscs154 | CustomTkinter GUI pages, theme, `app.py`, `main.py`; GUI integration and visualization | Integration testing, demo rehearsal, repository preparation |

All members contributed to testing, debugging, and the final viva
presentation.

---

## Additional Documentation

- [`VIVA_GUIDE.md`](VIVA_GUIDE.md) — short viva explanation of the data
  structures, their practical usage, complexity, and demo workflow.
- [`PROJECT_PLAN.md`](PROJECT_PLAN.md) — full architecture, business rules,
  phase checklist, testing plan, and changelog.
- [`AGENTS.md`](AGENTS.md) — coding conventions and contribution rules.

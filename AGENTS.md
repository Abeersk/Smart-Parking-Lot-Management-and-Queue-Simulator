# AGENTS.md

Instructions for anyone (human or AI agent) working on this repository.

## What this project is

**Smart Parking Lot Management and Queue Simulator** — a 3rd-semester Data
Structures group project. Python + CustomTkinter desktop app. Fixed-capacity
lot, waiting queue, activity log and undo. Read `PROJECT_PLAN.md` before
changing anything; it contains the architecture, business rules and phase
checklist.

**Current phase:** 4 complete (five-page CustomTkinter GUI with live refresh
and GUI tests). Phase 5 is polish and demo preparation.

## Golden rules

1. **Manual data structures only.** `Array`, `Queue`, `LinkedList` and `Stack`
   in `parking/data_structures/` must be written by hand.
   - Do **not** replace them with `list`, `dict`, `set`, `collections.deque`,
     `queue.Queue`, `heapq`, `dataclasses`-based shortcuts, or third-party
     containers.
   - A plain Python list is allowed **only** as raw storage inside `Array` and
     the circular `Queue` buffer. All behaviour (bounds checks, head/tail
     arithmetic, traversal) stays manual.
2. **Keep the GUI thin.** `parking/gui/` may only call `ParkingLot` methods and
   read snapshots. No parking rules, no data structure calls in the GUI. Pages
   store widgets, never their own copy of the data: `ParkingApp.handle_result`
   shows the message and `refresh()` re-reads every snapshot.
3. **One direction of dependency:**
   `gui -> services -> data_structures` and `services -> models/config`.
   Data structures must never import services or GUI.
4. **Beginner-friendly code.** Clear names, short functions, small docstrings,
   no metaclasses, decorators, async, threads, databases or web frameworks.
5. **Tests come with the code.** Any new rule or data structure operation needs
   a `unittest` test in `tests/`. The suite must stay green.

## Commands (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python main.py                 # launch the GUI
python -m unittest discover -v                      # run all tests
python -m unittest tests.test_queue -v              # one test file
```

On Linux/macOS use `source .venv/bin/activate` instead.

Always run tests from the project root so the `parking` package is importable.
The tests use only the standard library `unittest` module; no third-party test
runner is required.

## File map

| Path | Responsibility |
| --- | --- |
| `main.py` | Entry point; calls `parking.gui.app.run_app()` |
| `README.md` | Submission and GitHub documentation |
| `VIVA_GUIDE.md` | Short data-structure and workflow viva guide |
| `parking/config.py` | Capacity, grid size, rates, currency, app constants |
| `parking/models.py` | `Vehicle`, `ParkingSlot`, `Ticket`, `ParkingSession`, `OperationResult` |
| `parking/data_structures/array.py` | Fixed-size `Array` |
| `parking/data_structures/queue.py` | Circular `Queue` |
| `parking/data_structures/linked_list.py` | Singly `LinkedList` + `Node` |
| `parking/data_structures/stack.py` | `Stack` built on `Array` |
| `parking/services/billing.py` | Fee calculation and formatting |
| `parking/services/activity_log.py` | `LinkedList`-backed log |
| `parking/services/parking_history.py` | `LinkedList`-backed completed sessions |
| `parking/services/parking_lot.py` | Core business logic and rules |
| `parking/gui/theme.py` | Colors, fonts, spacing, time formatters |
| `parking/gui/panels.py` | Shared cards, headers, inputs and table helpers |
| `parking/gui/dashboard.py` | Counters and the colour-coded 4 × 5 grid |
| `parking/gui/registration.py` | Register, search, check out, undo |
| `parking/gui/waiting_queue.py` | FIFO waiting table |
| `parking/gui/history.py` | Completed sessions, search and delete |
| `parking/gui/visualizer.py` | Array, Queue, LinkedList and Stack view |
| `parking/gui/app.py` | Sidebar, pages, status bar, `run_app()` |
| `tests/` | One test file per module plus `test_smoke.py` and `test_gui.py` |

## Conventions

- Python 3.11+, PEP 8, 4-space indentation, `snake_case` functions,
  `PascalCase` classes, `UPPER_CASE` constants.
- Type hints on public functions; keep them simple (`str`, `int`, `list[dict]`,
  `Optional[...]`).
- Expected user mistakes (bad plate, full lot, empty queue) are reported with
  `OperationResult(ok=False, message=...)`, **not** by crashing the GUI.
  Programming errors (index out of range, pop from empty stack) raise
  `IndexError` / `OverflowError` / `ValueError`.
- Data structure methods raise:
  - `IndexError` for invalid index or empty pop/dequeue,
  - `OverflowError` for push/enqueue on a full structure,
  - `ValueError` for invalid constructor arguments (capacity <= 0).
- GUI text is short and user-facing; errors go in the status label, not
  `print()`.

## Data structure API contracts

- `Array(capacity)`: `get(i)`, `set(i, value)`, `clear(i)`,
  `first_empty_index()`, `count_filled()`, `to_list()`, `capacity()`,
  `is_empty()`, `is_full()`, `__len__`, `__iter__`, `filled_items()`.
- `Queue(capacity)`: `enqueue`, `dequeue`, `peek`, `is_empty`, `is_full`,
  `size`, `clear`, `to_list`, `remove` (extra O(n) operation used by undo).
- `LinkedList()`: `prepend`, `append`, `find`, `remove`, `size`, `is_empty`,
  `to_list`, `__iter__`. It keeps `head`, `tail` and a size counter, so
  `append` and `size` are O(1).
- `Stack(capacity)`: `push`, `pop`, `peek`, `is_empty`, `is_full`, `size`,
  `clear`, `to_list`, `capacity`, `__len__`, `__iter__`.

Do not change these signatures without updating the tests, the GUI and
`PROJECT_PLAN.md`.

## Parking rules (summary)

- Capacity 20, slots 1–20, 4 × 5 grid.
- Rates: Bike 20, Car 50, Truck 80 per hour (`parking/config.py`).
- Fee = `ceil(minutes / 60) * rate`, minimum 1 hour.
- Plate: trimmed, uppercase, 2–12 chars, letters/digits/dashes, unique among
  active vehicles.
- Lot full -> waiting queue (max 20). Free slot + waiting queue -> promote the
  front vehicle immediately. A promoted vehicle keeps its original entry time.
- Undo cancels the most recent registration that is still active (parked or
  queued). Exits are never undone; outdated entries are rejected and discarded.
- Completed sessions are stored newest-first in `ParkingHistory` (LinkedList)
  with entry/exit times and fee. Deleting a record does not change revenue.
- No persistence.

## When adding a feature

1. Re-read the relevant section of `PROJECT_PLAN.md`.
2. Write or update the test first (or together with the code).
3. Implement the smallest change in the correct layer.
4. Run `python -m unittest discover -v`.
5. Update the phase checklist and, if behaviour changed, the plan and README.

## Do not

- Do not add databases, web servers, login, threads, async or extra UI
  frameworks.
- Do not import `collections` in `parking/data_structures/`.
- Do not store GUI state separately from `ParkingLot`.
- Do not leave commented-out code, unused imports or debug prints.
- Do not commit `.venv/`, `__pycache__/` or test/tool caches.

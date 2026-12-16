# Viva Guide — Smart Parking Lot Management and Queue Simulator

**Team:** Fusion Four — Muhammad Abeer (25bscs109), Muhammad Shariq
(25bscs146), Abdul Sami KK (25bscs114), Ahmed Haneen (25bscs154)  
**Course:** Data Structures  
**Instructor:** Syed Mohid Hassan

This guide is a quick revision sheet for the viva: what each hand-written
data structure does, where it is used in the project, its complexity, and how
to explain the system workflow.

---

## 1. 30-Second Project Pitch

> The Smart Parking Lot Management and Queue Simulator is a Python and
> CustomTkinter desktop application for a fixed 20-slot parking lot. We
> implemented four data structures by hand: an Array for parking slots, a
> circular Queue for the waiting line, a singly LinkedList for parking history
> and the activity log, and a Stack for undo. The application validates plates,
> parks in the first free slot, queues vehicles when full, promotes the front
> waiting vehicle when a space frees, calculates fees, logs completed sessions,
> and safely undoes recent registrations. Everything is connected through a
> thin GUI that refreshes from live snapshots, and 117 unittest tests verify
> the structures, rules, and GUI synchronization.

---

## 2. Data Structures at a Glance

| Structure | Where it is used | Why this structure | Key operations | Complexity |
| --- | --- | --- | --- | --- |
| **Array** | `ParkingLot._slots` — 20 parking slots | Fixed number of slots; direct access by slot index | `get`, `set`, `clear`, `first_empty_index`, `count_filled` | Access/update O(1); search/count O(n) |
| **Queue** | `ParkingLot._waiting` — FIFO waiting line | Vehicles must be served in arrival order; fixed capacity 20 | `enqueue`, `dequeue`, `peek`, `remove` | enqueue/dequeue/peek O(1); `remove` O(n) |
| **LinkedList** | `ParkingHistory` and `ActivityLog` | Unbounded growing records; newest entry first; no shifting needed | `prepend`, `append`, `find`, `remove`, traverse | prepend/append O(1); search/remove O(n) |
| **Stack** | `ParkingLot._undo` — undo history | Most recent registration must be undone first (LIFO) | `push`, `pop`, `peek` | push/pop/peek O(1) |

A plain Python `list` is used **only** as raw storage inside `Array` and the
circular `Queue` buffer. All bounds checks, head/tail wrap-around, traversal,
and changes are written by hand.

---

## 3. Practical Usage in the System

### Array — parking slots

- `ParkingLot` creates `Array(20)`; each cell is either `None` (free) or a
  `ParkingSlot(number, ticket)`.
- Index `0` represents **slot 1**; index `19` represents **slot 20**.
- Check-in calls `first_empty_index()` to get the lowest free slot.
- Checkout and undo call `clear(ticket.slot_number - 1)` to free a slot.
- The Data Structures page prints each raw cell as `None` or the plate.

### Circular Queue — waiting line

- Holds `Vehicle` objects in arrival order; capacity is
  `config.MAX_WAITING = 20`.
- `head` is the front, `tail` is the next write position, and `count` tracks
  size. Both indexes wrap with `% capacity`, so no elements shift.
- When the lot is full, `check_in()` calls `enqueue(vehicle)`.
- When a slot frees, `_promote_next_waiting()` calls `dequeue()` and parks the
  front vehicle in the freed slot. Its original `entry_time` is preserved.
- `remove(item)` is an extra O(n) extension used only by undo when the most
  recent registration is still waiting. It rebuilds the queue without losing
  FIFO order.

### Stack — undo history

- Built on top of our own `Array` with a `top` counter.
- Every successful registration—parked **or** queued—calls `push(vehicle)`.
- `undo_last_check_in()` pops the top entry:
  - if the vehicle is still parked → free its slot, decrement check-ins,
    promote the next waiting vehicle if any;
  - if the vehicle is still waiting → remove it from the queue and decrement
    check-ins;
  - if the vehicle already exited → report it as outdated and discard the
    entry without changing state.
- Exits are **never** undone. Promotions do not add new undo entries.
- Capacity is `config.UNDO_CAPACITY = 50`. If the stack is full on a new
  check-in, outdated entries are pruned first (removing exited vehicles) so
  recent active registrations stay undoable and `Stack.push()` never crashes.

### Singly LinkedList — history and activity log

- Each `Node` holds one value and a `next` pointer. `LinkedList` keeps
  `head`, `tail`, and `_size`.
- The `tail` pointer makes `append()` O(1); the size counter makes `size()`
  O(1).
- `ParkingHistory.add(session)` uses `prepend`, so history is newest-first in
  O(1). Search and delete traverse the list in O(n).
- `ActivityLog.add(message)` also prepends a timestamped line, so the newest
  operation is first.
- Deleting a history record only removes that node; revenue and live counters
  do not change because that is record-keeping, not a checkout reversal.

---

## 4. System Workflow to Explain on the Board

1. **Start** — window opens on Dashboard with 20 free slots and zero stats.
2. **Register vehicle** — user enters plate + type (`Bike`, `Car`, `Truck`).
   - Plate is trimmed, uppercased, checked for 2–12 letters/digits/dashes,
     and checked for duplicates among both parked and waiting vehicles.
   - Unknown type or invalid plate → `OperationResult(ok=False, message)` and
     the GUI shows a red status message.
3. **Allocate** —
   - free slot → `Array.first_empty_index()`, create `Ticket`, store
     `ParkingSlot`, push vehicle onto undo `Stack`;
   - full lot → `Queue.enqueue(vehicle)` (unless queue is also full).
   - successful registration increments `check_ins`.
4. **Checkout** — find parked ticket by plate:
   - elapsed minutes come from the real clock, or from the optional manual
     demo minutes field;
   - fee = `ceil(minutes / 60) × rate`, minimum 1 hour;
   - clear the slot in `Array`, create `ParkingSession`, prepend to
     `ParkingHistory`, add revenue, increment `check_outs`;
   - if waiting queue is non-empty, dequeue its front vehicle and park it in
     the freed slot.
5. **Undo** — pop undo stack as described above.
6. **History search/delete** — `ParkingHistory.find(plate)` traverses newest
   first; deleting uses linked-list `remove`.
7. **GUI refresh** — `ParkingApp.handle_result()` shows the status message and
   calls `refresh()`. Every page re-reads snapshots from `ParkingLot`; the
   pages store widgets, not private copies of data.

### Key Rules and Numbers

- Capacity: **20 slots**, **4 × 5** grid, slots numbered **1–20**.
- Waiting queue capacity: **20**.
- Undo stack capacity: **50**.
- Rates per hour: **Bike Rs. 20**, **Car Rs. 50**, **Truck Rs. 80**.
- Fee example: Car for 61 minutes → `ceil(61/60) = 2 hours` → **Rs. 100**.
- Minimum charge is always **1 hour** (even for 0–60 minutes).
- No persistence: data disappears when the app exits.

---

## 5. Likely Viva Questions and Short Answers

**Q1. Why use an Array for parking slots instead of a list?**  
The lot has a fixed capacity of 20 and slots are accessed by index. Our manual
`Array` enforces fixed capacity, bounds checks, and shows how index-based
storage works; the built-in container is not used as the abstraction.

**Q2. Why a circular Queue?**  
Enqueue and dequeue are O(1) without shifting elements. Wrapping `head` and
`tail` with `% capacity` reuses freed space and preserves FIFO order.

**Q3. Why does Queue have `remove()` if a queue normally does not?**  
Undo must cancel the most recent registration even if that vehicle is still
waiting in the middle of the queue. `remove()` is a documented O(n) extension
that preserves the order of all remaining waiting vehicles.

**Q4. Why LinkedList for history instead of an Array?**  
History grows without a fixed limit, and we only need traversal, search,
delete, and insertion at the newest end. Prepending is O(1) with a head
pointer; no shifting or resizing is needed.

**Q5. Why keep a tail pointer in a singly linked list?**  
Without it, appending at the end would require walking to the last node in
O(n). With `_tail`, `append()` is O(1).

**Q6. Why is Stack built on top of Array?**  
It demonstrates composition: `Stack` reuses `Array` storage and keeps a `top`
counter. `push` writes at `top` and increments; `pop` decrements and clears the
cell. Both are O(1).

**Q7. Why is a vehicle's original entry time kept after promotion?**  
Waiting time is part of the customer's stay. When the queue front is promoted
to a slot, the same `Vehicle` object is moved, so `entry_time` and fee
calculation remain fair.

**Q8. What happens if a vehicle checks out and then undo is pressed?**  
The undo entry is outdated. `undo_last_check_in()` rejects it with “already
exited,” discards that entry, and changes no slot, queue, history, revenue, or
check-in state.

**Q9. How are duplicate plates prevented?**  
`check_in()` normalises the plate (trim + uppercase) and searches parked slots
and the waiting queue before accepting it. A vehicle that has exited may reuse
its plate.

**Q10. Why does deleting a history record not reduce revenue?**  
Revenue records money actually collected at checkout. History deletion is
only record management; the project rules explicitly keep live counters and
revenue unchanged.

**Q11. How does the GUI stay synchronized?**  
`ParkingApp.handle_result()` displays the result message and calls
`refresh()`. Each page re-reads `ParkingLot` snapshots (`stats`,
`slots_snapshot`, `waiting_snapshot`, `history_records`, `undo_snapshot`,
`activity_snapshot`). No page owns a duplicate data model. A hidden-window
unittest verifies Dashboard, Waiting Queue, History, and Visualizer stay in
sync.

**Q12. What are the main limitations?**  
Fixed 20-slot single-level lot, 20-vehicle queue, in-memory data only, no
login/payments/persistence, undo stack capped at 50 entries, and desktop GUI
requires Tk display support.

---

## 6. Five-Minute Demo Flow

1. Show the empty Dashboard and the Data Structures page.
2. Register a Bike, a Car, and a Truck; point out first-free-slot allocation.
3. Try a duplicate plate and an invalid plate → show validation messages.
4. Fill the lot (or register beyond capacity) → show waiting queue order.
5. Check out a parked vehicle using manual minutes (e.g. 61) → show fee,
   freed slot, history record, and automatic promotion from the queue.
6. Press Undo on a promoted or active registration → show stack changes.
   Checkout a vehicle and try to undo it → show outdated-entry rejection.
7. Open Parking History, search a plate, delete a record, and show revenue
   unchanged.
8. Open Data Structures page → point to Array, Queue, LinkedList, Stack, and
   recent operations matching the other pages.
9. Run the test suite from the project root:

   ```powershell
   python -m unittest discover -v
   ```

---

## 7. File Map for Quick Navigation

| File | What to open during viva |
| --- | --- |
| `parking/data_structures/array.py` | Fixed-size Array implementation |
| `parking/data_structures/queue.py` | Circular Queue and wrap-around logic |
| `parking/data_structures/linked_list.py` | Node, head/tail, prepend/append/remove |
| `parking/data_structures/stack.py` | Stack composed on Array |
| `parking/services/parking_lot.py` | All parking rules, promotion, checkout, undo, snapshots |
| `parking/services/billing.py` | Fee formula and currency formatter |
| `parking/gui/visualizer.py` | Live view of all four structures |
| `tests/test_parking_lot.py` | Business-rule scenarios |
| `tests/test_gui.py` | GUI wiring and hidden-window synchronization |

"""Core business logic of the parking simulator.

``ParkingLot`` is the only class the GUI talks to. It owns:

    slots   -> Array of ParkingSlot      (fixed capacity; None = free)
    waiting -> Queue of Vehicle          (FIFO when the lot is full)
    undo    -> Stack of Vehicle          (last registration first)
    history -> ParkingHistory            (LinkedList, newest first)
    log     -> ActivityLog               (LinkedList, newest first)

Business rules are described in PROJECT_PLAN.md section 7. Keep every rule in
this module; the GUI must not duplicate them.
"""

from datetime import datetime, timedelta
from typing import Callable, Optional

from parking import config
from parking.data_structures.array import Array
from parking.data_structures.queue import Queue
from parking.data_structures.stack import Stack
from parking.models import (
    OperationResult,
    ParkingSession,
    ParkingSlot,
    Ticket,
    Vehicle,
)
from parking.services.activity_log import ActivityLog
from parking.services.billing import calculate_fee, format_money
from parking.services.parking_history import ParkingHistory


class ParkingLot:
    """A fixed-capacity parking lot with a waiting queue and undo history."""

    def __init__(
        self,
        capacity: int = config.LOT_CAPACITY,
        clock: Optional[Callable[[], datetime]] = None,
    ) -> None:
        """Create an empty lot with ``capacity`` slots.

        Args:
            capacity: number of parking spaces (must be positive).
            clock: optional function returning the current time. Tests use a
                fake clock; the application uses ``datetime.now``.

        Raises:
            ValueError: if ``capacity`` is zero or negative.
        """
        if capacity <= 0:
            raise ValueError("Parking lot capacity must be greater than zero")

        self._capacity = capacity
        self._clock = clock if clock is not None else datetime.now

        # Each cell is None while the space is free, or a ParkingSlot with a
        # ticket while it is occupied. Index 0 is slot 1, index 1 is slot 2.
        self._slots = Array(capacity)

        self._waiting = Queue(config.MAX_WAITING)
        self._undo = Stack(config.UNDO_CAPACITY)

        self.history = ParkingHistory()
        self.log = ActivityLog()

        self._revenue = 0
        self._check_ins = 0
        self._check_outs = 0

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _now(self) -> datetime:
        """Return the current time from the injected clock. O(1)."""
        return self._clock()

    @staticmethod
    def _normalise_plate(plate: str) -> str:
        """Return an uppercase, trimmed plate number or raise ``ValueError``."""
        if not isinstance(plate, str):
            raise ValueError("Registration number must be text")

        cleaned = plate.strip().upper()
        if not cleaned:
            raise ValueError("Registration number cannot be empty")
        if not 2 <= len(cleaned) <= 12:
            raise ValueError("Registration number must be 2 to 12 characters")

        for char in cleaned:
            if not (char.isalnum() or char == "-"):
                raise ValueError(
                    "Registration number may only contain letters, digits and dashes"
                )
        if not any(char.isalnum() for char in cleaned):
            raise ValueError("Registration number must contain letters or digits")
        return cleaned

    def _find_ticket_by_vehicle(self, vehicle: Vehicle) -> Optional[Ticket]:
        """Find the ticket that holds this exact vehicle object. O(n)."""
        for slot in self._slots:
            if slot is not None and slot.ticket.vehicle is vehicle:
                return slot.ticket
        return None

    def _find_waiting_by_vehicle(self, vehicle: Vehicle) -> Optional[Vehicle]:
        """Find this exact vehicle object in the waiting queue. O(n)."""
        for waiting in self._waiting:
            if waiting is vehicle:
                return waiting
        return None

    def _prune_undo_stack(self) -> None:
        """Make room on a full undo stack by dropping outdated entries. O(n^2).

        Exits never remove their undo entry, so after many check-ins the stack
        can fill with vehicles that have already left. Those entries are no
        longer useful; keeping the active ones preserves the newest undo
        entries without crashing on ``Stack.push``.
        """
        active = []
        for vehicle in self._undo.to_list():
            if (
                self._find_ticket_by_vehicle(vehicle) is not None
                or self._find_waiting_by_vehicle(vehicle) is not None
            ):
                active.append(vehicle)

        # A custom large lot could still have too many active entries.
        room = self._undo.capacity() - 1
        if len(active) > room:
            active = active[len(active) - room:]

        self._undo.clear()
        for vehicle in active:
            self._undo.push(vehicle)

    def _promote_next_waiting(self, slot_number: int) -> Optional[str]:
        """Park the front waiting vehicle in ``slot_number``. O(1).

        Returns a short message when a vehicle was promoted, else ``None``.
        """
        if self._waiting.is_empty():
            return None

        vehicle = self._waiting.dequeue()
        ticket = Ticket(vehicle, slot_number)
        self._slots.set(
            slot_number - 1, ParkingSlot(number=slot_number, ticket=ticket)
        )
        self.log.add(f"{vehicle.plate} moved from the queue to slot {slot_number}.")
        return f"{vehicle.plate} was moved from the queue to slot {slot_number}."

    # ------------------------------------------------------------------
    # Public queries
    # ------------------------------------------------------------------

    def find_parked(self, plate: str) -> Optional[Ticket]:
        """Return the ticket for a parked vehicle, or ``None``. O(n)."""
        if not isinstance(plate, str):
            return None
        wanted = plate.strip().upper()
        for slot in self._slots:
            if slot is not None and slot.ticket.vehicle.plate == wanted:
                return slot.ticket
        return None

    def find_waiting(self, plate: str) -> Optional[Vehicle]:
        """Return a waiting vehicle by plate, or ``None``. O(n)."""
        if not isinstance(plate, str):
            return None
        wanted = plate.strip().upper()
        for vehicle in self._waiting:
            if vehicle.plate == wanted:
                return vehicle
        return None

    def search(self, plate: str) -> OperationResult:
        """Find a vehicle among the parked and waiting vehicles. O(n)."""
        wanted = plate.strip().upper() if isinstance(plate, str) else ""

        ticket = self.find_parked(wanted)
        if ticket is not None:
            message = (
                f"{wanted} is parked in slot {ticket.slot_number} "
                f"({ticket.vehicle.vehicle_type})."
            )
            return OperationResult(
                True, message, {"status": "parked", "ticket": ticket}
            )

        for position, vehicle in enumerate(self._waiting, start=1):
            if vehicle.plate == wanted:
                message = f"{wanted} is waiting at position {position}."
                return OperationResult(
                    True,
                    message,
                    {"status": "waiting", "position": position, "vehicle": vehicle},
                )

        return OperationResult(
            False, f"{wanted} is not parked or waiting.", {"status": "not_found"}
        )

    def slots_snapshot(self) -> list:
        """Return the slot table for the GUI. O(n).

        Each item is a dict: ``number``, ``is_free``, ``plate``,
        ``vehicle_type`` and ``entry_time``.
        """
        snapshot = []
        for index in range(self._capacity):
            slot = self._slots.get(index)
            number = index + 1
            if slot is None:
                snapshot.append(
                    {
                        "number": number,
                        "is_free": True,
                        "plate": None,
                        "vehicle_type": None,
                        "entry_time": None,
                    }
                )
            else:
                snapshot.append(
                    {
                        "number": number,
                        "is_free": False,
                        "plate": slot.ticket.vehicle.plate,
                        "vehicle_type": slot.ticket.vehicle.vehicle_type,
                        "entry_time": slot.ticket.vehicle.entry_time,
                    }
                )
        return snapshot

    def waiting_snapshot(self) -> list:
        """Return the waiting queue front-to-back as a list of dicts. O(n)."""
        snapshot = []
        for position, vehicle in enumerate(self._waiting, start=1):
            snapshot.append(
                {
                    "position": position,
                    "plate": vehicle.plate,
                    "vehicle_type": vehicle.vehicle_type,
                    "entry_time": vehicle.entry_time,
                }
            )
        return snapshot

    def history_snapshot(self) -> list:
        """Return the completed sessions, newest first, as plain dicts. O(n)."""
        snapshot = []
        for session in self.history.all():
            snapshot.append(
                {
                    "plate": session.plate,
                    "vehicle_type": session.vehicle_type,
                    "slot_number": session.slot_number,
                    "entry_time": session.entry_time,
                    "exit_time": session.exit_time,
                    "fee": session.fee,
                }
            )
        return snapshot

    def history_records(self) -> list:
        """Return completed sessions as objects, newest first. O(n).

        The GUI needs the objects to pass one record back when deleting it.
        """
        return self.history.all()

    def undo_snapshot(self, limit: int = 10) -> dict:
        """Return the undo stack for the visualizer. O(n^2) worst case.

        Entries are top-first. ``state`` is computed from the live lot:
        ``"parked"``, ``"waiting"`` or ``"left"`` for an outdated entry.
        """
        entries = []
        for vehicle in self._undo:
            if len(entries) >= limit:
                break

            if self._find_ticket_by_vehicle(vehicle) is not None:
                state = "parked"
            elif self._find_waiting_by_vehicle(vehicle) is not None:
                state = "waiting"
            else:
                state = "left"

            entries.append(
                {
                    "plate": vehicle.plate,
                    "vehicle_type": vehicle.vehicle_type,
                    "state": state,
                }
            )

        return {
            "size": self._undo.size(),
            "capacity": self._undo.capacity(),
            "entries": entries,
        }

    def activity_snapshot(self, limit: int = 30) -> list:
        """Return recent log lines, newest first. O(n)."""
        return self.log.recent(limit)

    def find_history(self, plate: str) -> list:
        """Return completed sessions for ``plate``, newest first. O(n)."""
        wanted = plate.strip().upper() if isinstance(plate, str) else ""
        return self.history.find(wanted)

    def stats(self) -> dict:
        """Return the current counters used by the GUI. O(n)."""
        occupied = self._slots.count_filled()
        return {
            "capacity": self._capacity,
            "occupied": occupied,
            "free": self._capacity - occupied,
            "waiting": self._waiting.size(),
            "revenue": self._revenue,
            "check_ins": self._check_ins,
            "check_outs": self._check_outs,
            "history": self.history.size(),
        }

    # ------------------------------------------------------------------
    # Public actions
    # ------------------------------------------------------------------

    def check_in(self, plate: str, vehicle_type: str) -> OperationResult:
        """Register and park a vehicle, or queue it when the lot is full. O(n).

        Steps:
            1. Validate and normalise the plate.
            2. Reject a plate that is already parked or already waiting.
            3. Reject an unknown vehicle type.
            4. Park in the first free slot and push an undo entry.
            5. If the lot is full, enqueue the vehicle (FIFO).
        """
        try:
            normalised = self._normalise_plate(plate)
        except ValueError as error:
            return OperationResult(False, str(error))

        if isinstance(vehicle_type, str):
            vehicle_type = vehicle_type.strip()
        else:
            vehicle_type = ""

        if vehicle_type not in config.VEHICLE_TYPES:
            choices = ", ".join(config.VEHICLE_TYPES)
            return OperationResult(False, f"Unknown vehicle type. Choose {choices}.")

        if self.find_parked(normalised) is not None:
            return OperationResult(False, f"{normalised} is already parked.")
        if self.find_waiting(normalised) is not None:
            return OperationResult(False, f"{normalised} is already waiting.")

        vehicle = Vehicle(normalised, vehicle_type, self._now())

        empty_index = self._slots.first_empty_index()
        if empty_index == -1 and self._waiting.is_full():
            return OperationResult(False, "Parking lot and waiting queue are full.")

        if self._undo.is_full():
            self._prune_undo_stack()

        if empty_index != -1:
            slot_number = empty_index + 1
            ticket = Ticket(vehicle, slot_number)
            self._slots.set(
                empty_index, ParkingSlot(number=slot_number, ticket=ticket)
            )
            self._undo.push(vehicle)
            self._check_ins += 1
            self.log.add(f"{normalised} parked in slot {slot_number}.")
            return OperationResult(
                True, f"{normalised} parked in slot {slot_number}.", ticket
            )

        self._waiting.enqueue(vehicle)
        self._undo.push(vehicle)
        self._check_ins += 1
        position = self._waiting.size()
        self.log.add(f"{normalised} joined the waiting queue (position {position}).")
        return OperationResult(
            True,
            f"Lot is full. {normalised} is waiting at position {position}.",
            vehicle,
        )

    def check_out(self, plate: str, minutes: Optional[int] = None) -> OperationResult:
        """Free the slot of ``plate``, charge the fee and promote the queue. O(n).

        Args:
            plate: plate number of a parked vehicle.
            minutes: optional manual stay length for demos; when ``None`` the
                real time since check-in is used.

        A completed session is stored in the history Linked List. Exits are
        never undone; an undo entry for this vehicle becomes outdated.
        """
        wanted = plate.strip().upper() if isinstance(plate, str) else ""
        ticket = self.find_parked(wanted)

        if ticket is None:
            if self.find_waiting(wanted) is not None:
                return OperationResult(
                    False, f"{wanted} is still waiting; it has not parked yet."
                )
            return OperationResult(False, f"{wanted} is not parked in the lot.")

        if minutes is not None and not isinstance(minutes, int):
            return OperationResult(False, "Minutes parked must be a whole number.")
        if minutes is not None and minutes < 0:
            return OperationResult(False, "Minutes parked cannot be negative.")

        entry_time = ticket.vehicle.entry_time
        if minutes is None:
            exit_time = self._now()
            elapsed = int((exit_time - entry_time).total_seconds() // 60)
            elapsed = max(0, elapsed)   # protect against a clock that moved back
        else:
            elapsed = minutes
            exit_time = entry_time + timedelta(minutes=minutes)

        fee = calculate_fee(ticket.vehicle.vehicle_type, elapsed)

        # Release the slot first, then save the session.
        self._slots.clear(ticket.slot_number - 1)

        session = ParkingSession(
            plate=ticket.vehicle.plate,
            vehicle_type=ticket.vehicle.vehicle_type,
            slot_number=ticket.slot_number,
            entry_time=entry_time,
            exit_time=exit_time,
            fee=fee,
        )
        self.history.add(session)
        self._revenue += fee
        self._check_outs += 1
        self.log.add(
            f"{session.plate} left slot {session.slot_number}; fee {format_money(fee)}."
        )

        message = (
            f"{session.plate} checked out from slot {session.slot_number}. "
            f"Fee: {format_money(fee)}."
        )
        promotion = self._promote_next_waiting(session.slot_number)
        if promotion is not None:
            message += " " + promotion

        return OperationResult(
            True,
            message,
            {"fee": fee, "session": session, "promoted": promotion is not None},
        )

    def undo_last_check_in(self) -> OperationResult:
        """Cancel the most recent registration that is still active. O(n).

        Parked and waiting vehicles can both be undone. A vehicle that has
        already exited cannot be undone; its entry is reported as outdated and
        discarded without touching any slot, the queue or the history.
        """
        if self._undo.is_empty():
            return OperationResult(False, "Nothing to undo.")

        vehicle = self._undo.pop()
        plate = vehicle.plate

        # The vehicle may still be parked, even if it was queued originally.
        ticket = self._find_ticket_by_vehicle(vehicle)
        if ticket is not None:
            self._slots.clear(ticket.slot_number - 1)
            self._check_ins -= 1
            self.log.add(f"Undo: {plate} removed from slot {ticket.slot_number}.")
            message = f"Undo: {plate} removed from slot {ticket.slot_number}."
            promotion = self._promote_next_waiting(ticket.slot_number)
            if promotion is not None:
                message += " " + promotion
            return OperationResult(True, message, ticket)

        # Otherwise the vehicle may still be waiting in the queue.
        waiting_vehicle = self._find_waiting_by_vehicle(vehicle)
        if waiting_vehicle is not None:
            self._waiting.remove(waiting_vehicle)
            self._check_ins -= 1
            self.log.add(f"Undo: {plate} removed from the waiting queue.")
            return OperationResult(
                True, f"Undo: {plate} removed from the waiting queue.", waiting_vehicle
            )

        # The vehicle already left the lot: this undo entry is outdated.
        return OperationResult(
            False, f"Undo not possible: {plate} has already exited."
        )

    def delete_history_record(self, session: ParkingSession) -> OperationResult:
        """Delete one completed session from the history list. O(n).

        Deleting a record is only record keeping: it does not change revenue,
        occupancy or any other live counter.
        """
        if not isinstance(session, ParkingSession):
            return OperationResult(False, "That is not a parking history record.")

        if self.history.remove(session):
            self.log.add(f"History record for {session.plate} deleted.")
            return OperationResult(
                True, f"History record for {session.plate} deleted."
            )
        return OperationResult(False, "History record not found.")

    def reset(self) -> None:
        """Clear the slots, queue, undo stack, history, log and counters. O(n)."""
        for index in range(self._capacity):
            self._slots.clear(index)

        self._waiting.clear()
        self._undo.clear()
        self.history.clear()
        self.log.clear()
        self._revenue = 0
        self._check_ins = 0
        self._check_outs = 0

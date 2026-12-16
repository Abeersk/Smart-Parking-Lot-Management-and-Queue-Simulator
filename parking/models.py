"""Plain data models used by the simulator.

These are simple ``dataclass`` containers. They hold data only; all behaviour
(validation, fees, queueing) lives in ``parking.services``.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional


@dataclass
class Vehicle:
    """A vehicle that wants to use the parking lot.

    ``plate`` is the registration number shown to the user (for example
    ``"ABC-123"``). ``entry_time`` defaults to the moment the object is
    created, so tests can pass a fixed datetime when they need one.
    """

    plate: str
    vehicle_type: str                       # one of config.VEHICLE_TYPES
    entry_time: datetime = field(default_factory=datetime.now)


@dataclass
class ParkingSlot:
    """One fixed cell of the parking lot.

    ``ticket`` is ``None`` while the slot is free.
    """

    number: int                     # 1-based slot number shown in the GUI
    ticket: Optional["Ticket"] = None

    def is_free(self) -> bool:
        """Return ``True`` when no vehicle is parked in this slot."""
        return self.ticket is None


@dataclass
class Ticket:
    """A vehicle that is currently parked in a slot.

    The entry time lives on the vehicle: ``ticket.vehicle.entry_time``.
    """

    vehicle: Vehicle
    slot_number: int


@dataclass
class ParkingSession:
    """A finished parking stay stored in the history list."""

    plate: str
    vehicle_type: str
    slot_number: int
    entry_time: datetime
    exit_time: datetime
    fee: int


@dataclass
class OperationResult:
    """Result returned by every ``ParkingLot`` action.

    The GUI shows ``message`` to the user and uses ``ok`` to pick the color.
    ``data`` may carry extra information (a ticket, a fee, ...).
    """

    ok: bool
    message: str
    data: Optional[Any] = None

"""Fee calculation for a completed parking stay.

Rule: ``fee = ceil(minutes / 60) * hourly rate``, with a minimum of one hour.

Time complexity: O(1).
"""

import math

from parking import config


def calculate_fee(vehicle_type: str, minutes: int) -> int:
    """Return the parking fee for ``minutes`` in the given vehicle type.

    Args:
        vehicle_type: one of ``config.VEHICLE_TYPES`` (e.g. ``"Car"``).
        minutes: whole minutes the vehicle stayed; must not be negative.

    Returns:
        The fee as a whole number in ``config.CURRENCY``.

    Raises:
        ValueError: for an unknown vehicle type or negative minutes.
    """
    if vehicle_type not in config.RATES_PER_HOUR:
        raise ValueError(f"Unknown vehicle type: {vehicle_type}")
    if minutes < 0:
        raise ValueError("Minutes cannot be negative")

    # Round up to whole hours, but always charge at least one hour.
    hours = max(1, math.ceil(minutes / 60))
    return hours * config.RATES_PER_HOUR[vehicle_type]


def format_money(amount: int) -> str:
    """Return ``amount`` with the currency, e.g. ``"Rs. 50"``. O(1)."""
    return f"{config.CURRENCY} {amount}"

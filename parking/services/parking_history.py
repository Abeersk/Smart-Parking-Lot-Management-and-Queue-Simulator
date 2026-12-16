"""Parking history backed by our own ``LinkedList``.

A completed session is added at the head, so the newest record is first and
insertion is O(1). Searching and deleting walk the list, which is O(n).

This class only stores records. It never changes the live parking lot, so
deleting a record does not change revenue or occupancy.
"""

from parking.data_structures.linked_list import LinkedList
from parking.models import ParkingSession


class ParkingHistory:
    """A newest-first list of completed parking sessions."""

    def __init__(self) -> None:
        """Create an empty history."""
        self._records = LinkedList()

    def add(self, session: ParkingSession) -> None:
        """Store a completed session at the front of the list. O(1)."""
        self._records.prepend(session)

    def all(self) -> list:
        """Return every session, newest first. O(n)."""
        return self._records.to_list()

    def find(self, plate: str) -> list:
        """Return all sessions for ``plate``, newest first. O(n)."""
        matches = []
        for session in self._records:
            if session.plate == plate:
                matches.append(session)
        return matches

    def remove(self, session: ParkingSession) -> bool:
        """Delete one session record. O(n).

        Returns ``True`` if the record was found and removed.
        """
        return self._records.remove(session)

    def size(self) -> int:
        """Return the number of stored sessions. O(1)."""
        return self._records.size()

    def clear(self) -> None:
        """Remove every record. O(1)."""
        self._records.clear()

    def __len__(self) -> int:
        """Return the number of stored sessions (same as ``size``). O(1)."""
        return self._records.size()

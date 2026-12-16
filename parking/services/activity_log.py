"""Activity log backed by our own ``LinkedList``.

Every action adds one short timestamped line. The newest entry is stored at the
head of the linked list, so adding is O(1) and reading the newest entries only
walks a small part of the list.

Time complexity:
    add        O(1)
    recent     O(n) in the worst case
    size       O(1)
"""

from datetime import datetime

from parking.data_structures.linked_list import LinkedList


class ActivityLog:
    """A newest-first log of what happened in the simulator."""

    def __init__(self) -> None:
        """Create an empty log."""
        self._entries = LinkedList()

    def add(self, message: str) -> None:
        """Add a timestamped entry at the top of the log. O(1)."""
        stamp = datetime.now().strftime("%H:%M:%S")
        self._entries.prepend(f"{stamp}  {message}")

    def recent(self, limit: int = 30) -> list:
        """Return up to ``limit`` entries, newest first. O(n)."""
        entries = []
        for entry in self._entries:
            if len(entries) >= limit:
                break
            entries.append(entry)
        return entries

    def size(self) -> int:
        """Return how many entries the log holds. O(1)."""
        return self._entries.size()

    def clear(self) -> None:
        """Remove every entry. O(1)."""
        self._entries.clear()

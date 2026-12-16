"""Stack implemented by hand on top of our own ``Array``.

This is a small composition example: the stack stores its items in an
``Array`` and keeps a ``top`` counter. ``list.append`` / ``list.pop`` are not
used as the stack.

Time complexity:
    push / pop / peek   O(1)
    clear / to_list     O(n)
"""

from typing import Any, Iterator, Optional

from parking.data_structures.array import Array


class Stack:
    """A last-in-first-out (LIFO) stack with a fixed capacity."""

    def __init__(self, capacity: int) -> None:
        """Create an empty stack backed by ``Array(capacity)``.

        Raises:
            ValueError: if ``capacity`` is zero or negative.
        """
        # The Array validates the capacity and raises ValueError if it is bad.
        self._items = Array(capacity)
        self._top = 0   # number of items; the top item is at index _top - 1

    def capacity(self) -> int:
        """Return the fixed maximum number of items. O(1)."""
        return self._items.capacity()

    def size(self) -> int:
        """Return the number of items on the stack. O(1)."""
        return self._top

    def is_empty(self) -> bool:
        """Return ``True`` when the stack has no items. O(1)."""
        return self._top == 0

    def is_full(self) -> bool:
        """Return ``True`` when the stack cannot hold another item. O(1)."""
        return self._top == self._items.capacity()

    def push(self, item: Any) -> None:
        """Put ``item`` on top of the stack. O(1).

        Raises:
            OverflowError: if the stack is full.
        """
        if self.is_full():
            raise OverflowError("Stack is full")
        self._items.set(self._top, item)
        self._top += 1

    def pop(self) -> Any:
        """Remove and return the top item. O(1).

        Raises:
            IndexError: if the stack is empty.
        """
        if self.is_empty():
            raise IndexError("Stack is empty")
        self._top -= 1
        item = self._items.get(self._top)
        self._items.clear(self._top)   # free the cell
        return item

    def peek(self) -> Optional[Any]:
        """Return the top item without removing it. O(1).

        Returns ``None`` when the stack is empty.
        """
        if self.is_empty():
            return None
        return self._items.get(self._top - 1)

    def clear(self) -> None:
        """Remove every item and reset the top counter. O(n)."""
        for index in range(self._top):
            self._items.clear(index)
        self._top = 0

    def to_list(self) -> list:
        """Return the items from bottom to top. O(n)."""
        items = []
        for index in range(self._top):
            items.append(self._items.get(index))
        return items

    def __len__(self) -> int:
        """Return the number of items (same as ``size``). O(1)."""
        return self._top

    def __iter__(self) -> Iterator[Any]:
        """Iterate from the top down to the bottom. O(n)."""
        for index in range(self._top - 1, -1, -1):
            yield self._items.get(index)

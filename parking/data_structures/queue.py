"""Circular Queue implemented by hand.

The queue keeps a fixed-size buffer plus ``head``, ``tail`` and ``count``
counters. Because both indexes wrap around with ``% capacity``, enqueue and
dequeue never shift the other items.

Time complexity:
    enqueue / dequeue / peek   O(1)
    to_list / iteration        O(n)
"""

from typing import Any, Iterator, Optional


class Queue:
    """A first-in-first-out (FIFO) queue with a fixed capacity."""

    def __init__(self, capacity: int) -> None:
        """Create an empty queue that can hold ``capacity`` items.

        Raises:
            ValueError: if ``capacity`` is zero or negative.
        """
        if capacity <= 0:
            raise ValueError("Queue capacity must be greater than zero")
        self._capacity = capacity
        self._buffer: list = [None] * capacity
        self._head = 0    # index of the front item
        self._tail = 0    # index where the next item will be written
        self._count = 0   # number of items currently stored

    def capacity(self) -> int:
        """Return the fixed maximum number of items. O(1)."""
        return self._capacity

    def size(self) -> int:
        """Return the number of items in the queue. O(1)."""
        return self._count

    def is_empty(self) -> bool:
        """Return ``True`` when the queue holds no items. O(1)."""
        return self._count == 0

    def is_full(self) -> bool:
        """Return ``True`` when the queue cannot hold another item. O(1)."""
        return self._count == self._capacity

    def enqueue(self, item: Any) -> None:
        """Add ``item`` at the back of the queue. O(1).

        Raises:
            OverflowError: if the queue is full.
        """
        if self.is_full():
            raise OverflowError("Queue is full")
        self._buffer[self._tail] = item
        # Move the tail forward and wrap around at the end of the buffer.
        self._tail = (self._tail + 1) % self._capacity
        self._count += 1

    def dequeue(self) -> Any:
        """Remove and return the item at the front. O(1).

        Raises:
            IndexError: if the queue is empty.
        """
        if self.is_empty():
            raise IndexError("Queue is empty")
        item = self._buffer[self._head]
        self._buffer[self._head] = None   # release the old reference
        # Move the head forward and wrap around at the end of the buffer.
        self._head = (self._head + 1) % self._capacity
        self._count -= 1
        return item

    def peek(self) -> Optional[Any]:
        """Return the front item without removing it. O(1).

        Returns ``None`` when the queue is empty.
        """
        if self.is_empty():
            return None
        return self._buffer[self._head]

    def remove(self, item: Any) -> bool:
        """Remove the first occurrence of ``item``, keeping FIFO order. O(n).

        This is an extra operation used by the undo feature: a queued vehicle
        can be cancelled before it reaches the front. A classic queue does not
        need it, so it is documented as an extension.

        Returns ``True`` if the item was found and removed.
        """
        items = self.to_list()
        remaining = []
        found = False
        for value in items:
            if not found and value == item:
                found = True
                continue
            remaining.append(value)

        if not found:
            return False

        # Rebuild the circular buffer in the same front-to-back order.
        self.clear()
        for value in remaining:
            self.enqueue(value)
        return True

    def clear(self) -> None:
        """Remove every item and reset the counters. O(n)."""
        self._buffer = [None] * self._capacity
        self._head = 0
        self._tail = 0
        self._count = 0

    def to_list(self) -> list:
        """Return a copy of the items from front to back. O(n)."""
        items = []
        for offset in range(self._count):
            index = (self._head + offset) % self._capacity
            items.append(self._buffer[index])
        return items

    def __len__(self) -> int:
        """Return the number of items (same as ``size``). O(1)."""
        return self._count

    def __iter__(self) -> Iterator[Any]:
        """Iterate from front to back without removing anything. O(n)."""
        for offset in range(self._count):
            index = (self._head + offset) % self._capacity
            yield self._buffer[index]

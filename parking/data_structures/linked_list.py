"""Singly Linked List implemented by hand.

A ``LinkedList`` keeps a ``head`` reference, a ``tail`` reference and a size
counter. The tail pointer makes ``append`` O(1) instead of O(n), and the
counter makes ``size`` O(1).

Time complexity:
    prepend / append      O(1)
    find / remove         O(n)
    size                  O(1)
    to_list / iteration   O(n)
"""

from typing import Any, Iterator, Optional


class Node:
    """A single node: one value plus a pointer to the next node."""

    def __init__(self, value: Any) -> None:
        self.value = value
        self.next: Optional["Node"] = None


class LinkedList:
    """A singly linked list of values."""

    def __init__(self) -> None:
        """Create an empty list (``head`` and ``tail`` are ``None``)."""
        self._head: Optional[Node] = None
        self._tail: Optional[Node] = None   # lets append run in O(1)
        self._size = 0

    def is_empty(self) -> bool:
        """Return ``True`` when the list has no nodes. O(1)."""
        return self._size == 0

    def size(self) -> int:
        """Return the number of nodes. O(1) thanks to the counter."""
        return self._size

    def prepend(self, value: Any) -> None:
        """Insert ``value`` at the front of the list. O(1)."""
        node = Node(value)
        node.next = self._head
        self._head = node
        if self._tail is None:      # the list was empty
            self._tail = node
        self._size += 1

    def append(self, value: Any) -> None:
        """Insert ``value`` at the end of the list. O(1) thanks to ``_tail``."""
        node = Node(value)
        if self._tail is None:      # the list is empty
            self._head = node
            self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def find(self, value: Any) -> Optional[Node]:
        """Return the first node whose value equals ``value``, else ``None``. O(n)."""
        current = self._head
        while current is not None:
            if current.value == value:
                return current
            current = current.next
        return None

    def remove(self, value: Any) -> bool:
        """Remove the first node whose value equals ``value``. O(n).

        Returns ``True`` if a node was removed, ``False`` if not found.
        """
        previous: Optional[Node] = None
        current = self._head

        while current is not None:
            if current.value == value:
                if previous is None:            # removing the head
                    self._head = current.next
                else:
                    previous.next = current.next
                if current is self._tail:       # keep the tail pointer valid
                    self._tail = previous
                self._size -= 1
                return True
            previous = current
            current = current.next

        return False

    def clear(self) -> None:
        """Drop every node by resetting the references. O(1)."""
        self._head = None
        self._tail = None
        self._size = 0

    def to_list(self) -> list:
        """Return the values in order as a plain list. O(n)."""
        values = []
        current = self._head
        while current is not None:
            values.append(current.value)
            current = current.next
        return values

    def __len__(self) -> int:
        """Return the number of nodes (same as ``size``). O(1)."""
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Yield the values from head to tail. O(n)."""
        current = self._head
        while current is not None:
            yield current.value
            current = current.next

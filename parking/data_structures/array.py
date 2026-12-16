"""Fixed-size Array implemented by hand.

The built-in ``list`` is used only as the raw storage block. Bounds checks,
searching for empty cells, copying and traversal are all written manually.

Time complexity:
    get / set / clear   O(1)
    first_empty_index   O(n)
    count_filled        O(n)
    to_list / iteration O(n)
"""

from typing import Any, Iterator, Optional


class Array:
    """A fixed-capacity array of items. Empty cells contain ``None``."""

    def __init__(self, capacity: int) -> None:
        """Create ``capacity`` empty cells.

        Raises:
            ValueError: if ``capacity`` is zero or negative.
        """
        if capacity <= 0:
            raise ValueError("Array capacity must be greater than zero")
        self._capacity = capacity
        # Raw storage only: every operation below is implemented by hand.
        self._data: list = [None] * capacity

    def capacity(self) -> int:
        """Return the fixed number of cells. O(1)."""
        return self._capacity

    def __len__(self) -> int:
        """Return the number of filled cells. O(n)."""
        return self.count_filled()

    def is_empty(self) -> bool:
        """Return ``True`` when every cell is ``None``. O(n)."""
        return self.count_filled() == 0

    def is_full(self) -> bool:
        """Return ``True`` when no cell is ``None``. O(n)."""
        return self.count_filled() == self._capacity

    def _check_index(self, index: int) -> None:
        """Raise ``IndexError`` when ``index`` is outside the array. O(1)."""
        if index < 0 or index >= self._capacity:
            raise IndexError(f"Index {index} is outside 0..{self._capacity - 1}")

    def get(self, index: int) -> Optional[Any]:
        """Return the value stored at ``index``. O(1).

        Raises:
            IndexError: if ``index`` is outside ``0..capacity-1``.
        """
        self._check_index(index)
        return self._data[index]

    def set(self, index: int, value: Any) -> None:
        """Store ``value`` at ``index``. O(1).

        Raises:
            IndexError: if ``index`` is outside ``0..capacity-1``.
        """
        self._check_index(index)
        self._data[index] = value

    def clear(self, index: int) -> None:
        """Set the cell at ``index`` back to ``None``. O(1).

        Raises:
            IndexError: if ``index`` is outside ``0..capacity-1``.
        """
        self._check_index(index)
        self._data[index] = None

    def first_empty_index(self) -> int:
        """Return the first index holding ``None``, or -1 when full. O(n)."""
        for index in range(self._capacity):
            if self._data[index] is None:
                return index
        return -1

    def count_filled(self) -> int:
        """Count the cells that are not ``None``. O(n)."""
        filled = 0
        for index in range(self._capacity):
            if self._data[index] is not None:
                filled += 1
        return filled

    def filled_items(self) -> Iterator[Any]:
        """Yield only the values that are not ``None``, in order. O(n)."""
        for index in range(self._capacity):
            value = self._data[index]
            if value is not None:
                yield value

    def to_list(self) -> list:
        """Return a plain list copy of every cell. O(n)."""
        return list(self._data)

    def __iter__(self) -> Iterator[Optional[Any]]:
        """Visit every cell, including empty (``None``) ones. O(n)."""
        for index in range(self._capacity):
            yield self._data[index]

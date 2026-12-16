"""Unit tests for the manual fixed-size Array using unittest."""

import unittest

from parking.data_structures.array import Array


class ArrayTests(unittest.TestCase):
    """Tests for Array bounds, helpers and iteration."""

    def test_new_array_has_capacity_and_is_empty(self) -> None:
        array = Array(4)
        self.assertEqual(array.capacity(), 4)
        self.assertEqual(len(array), 0)
        self.assertIs(array.is_empty(), True)
        self.assertIs(array.is_full(), False)

    def test_get_and_set_first_and_last_index(self) -> None:
        array = Array(3)
        array.set(0, "A")
        array.set(2, "C")
        self.assertEqual(array.get(0), "A")
        self.assertIsNone(array.get(1))
        self.assertEqual(array.get(2), "C")

    def test_get_set_and_clear_raise_index_error(self) -> None:
        array = Array(3)
        for index in (-1, 3):
            with self.subTest(index=index):
                with self.assertRaises(IndexError):
                    array.get(index)
                with self.assertRaises(IndexError):
                    array.set(index, "X")
                with self.assertRaises(IndexError):
                    array.clear(index)

    def test_first_empty_index_on_empty_array(self) -> None:
        self.assertEqual(Array(3).first_empty_index(), 0)

    def test_first_empty_index_returns_first_gap(self) -> None:
        array = Array(4)
        array.set(0, "A")
        array.set(1, "B")
        array.set(3, "D")
        self.assertEqual(array.first_empty_index(), 2)

    def test_first_empty_index_returns_minus_one_when_full(self) -> None:
        array = Array(2)
        array.set(0, "A")
        array.set(1, "B")
        self.assertEqual(array.first_empty_index(), -1)
        self.assertIs(array.is_full(), True)

    def test_count_filled_matches_len(self) -> None:
        array = Array(4)
        array.set(0, "A")
        array.set(3, "D")
        self.assertEqual(array.count_filled(), 2)
        self.assertEqual(len(array), 2)
        self.assertIs(array.is_empty(), False)

    def test_clear_frees_only_one_cell(self) -> None:
        array = Array(3)
        array.set(0, "A")
        array.set(1, "B")
        array.clear(0)
        self.assertIsNone(array.get(0))
        self.assertEqual(array.get(1), "B")

    def test_to_list_returns_a_copy(self) -> None:
        array = Array(2)
        array.set(0, "A")
        snapshot = array.to_list()
        snapshot[0] = "changed"
        self.assertEqual(array.get(0), "A")

    def test_iteration_visits_every_cell(self) -> None:
        array = Array(3)
        array.set(1, "B")
        self.assertEqual(list(array), [None, "B", None])

    def test_filled_items_skips_empty_cells(self) -> None:
        array = Array(3)
        array.set(0, "A")
        array.set(2, "C")
        self.assertEqual(list(array.filled_items()), ["A", "C"])

    def test_invalid_capacity_raises_value_error(self) -> None:
        for capacity in (0, -1):
            with self.subTest(capacity=capacity):
                with self.assertRaises(ValueError):
                    Array(capacity)


if __name__ == "__main__":
    unittest.main()

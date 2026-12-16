"""Unit tests for the manual singly LinkedList using unittest."""

import unittest

from parking.data_structures.linked_list import LinkedList


class LinkedListTests(unittest.TestCase):
    """Tests for append, prepend, find, remove and traversal."""

    def test_new_list_is_empty(self) -> None:
        values = LinkedList()
        self.assertIs(values.is_empty(), True)
        self.assertEqual(values.size(), 0)
        self.assertEqual(len(values), 0)
        self.assertEqual(values.to_list(), [])

    def test_append_keeps_insertion_order(self) -> None:
        values = LinkedList()
        values.append("A")
        values.append("B")
        values.append("C")
        self.assertEqual(values.to_list(), ["A", "B", "C"])

    def test_prepend_puts_newest_value_first(self) -> None:
        values = LinkedList()
        values.prepend("B")
        values.prepend("A")
        self.assertEqual(values.to_list(), ["A", "B"])

    def test_size_and_len_after_mixed_inserts(self) -> None:
        values = LinkedList()
        values.append("A")
        values.prepend("B")
        self.assertEqual(values.size(), 2)
        self.assertEqual(len(values), 2)

    def test_find_returns_node_or_none(self) -> None:
        values = LinkedList()
        values.append("A")
        node = values.find("A")
        self.assertIsNotNone(node)
        self.assertEqual(node.value, "A")
        self.assertIsNone(values.find("Z"))

    def test_remove_first_matching_node(self) -> None:
        values = LinkedList()
        values.append("A")
        values.append("B")
        values.append("B")
        self.assertIs(values.remove("B"), True)
        self.assertEqual(values.to_list(), ["A", "B"])

    def test_remove_missing_value_returns_false(self) -> None:
        values = LinkedList()
        values.append("A")
        self.assertIs(values.remove("Z"), False)
        self.assertEqual(values.to_list(), ["A"])

    def test_remove_head_and_tail(self) -> None:
        values = LinkedList()
        for value in ("A", "B", "C"):
            values.append(value)
        self.assertIs(values.remove("A"), True)
        self.assertIs(values.remove("C"), True)
        self.assertEqual(values.to_list(), ["B"])
        self.assertEqual(values.size(), 1)

    def test_append_after_tail_removed_keeps_tail_pointer_valid(self) -> None:
        # If remove() forgets to move the tail pointer, this append is lost.
        values = LinkedList()
        values.append("A")
        values.append("B")
        values.remove("B")
        values.append("C")
        self.assertEqual(values.to_list(), ["A", "C"])

    def test_iteration_matches_to_list(self) -> None:
        values = LinkedList()
        values.append("A")
        values.append("B")
        self.assertEqual(list(values), ["A", "B"])

    def test_clear_empties_list_for_reuse(self) -> None:
        values = LinkedList()
        values.append("A")
        values.clear()
        self.assertIs(values.is_empty(), True)
        values.append("B")
        self.assertEqual(values.to_list(), ["B"])


if __name__ == "__main__":
    unittest.main()

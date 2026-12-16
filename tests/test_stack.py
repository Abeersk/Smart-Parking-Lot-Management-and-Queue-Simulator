"""Unit tests for the manual Stack (built on our Array) using unittest."""

import unittest

from parking.data_structures.stack import Stack


class StackTests(unittest.TestCase):
    """Tests for LIFO order, errors and composition with Array."""

    def test_new_stack_is_empty(self) -> None:
        stack = Stack(3)
        self.assertEqual(stack.capacity(), 3)
        self.assertEqual(stack.size(), 0)
        self.assertEqual(len(stack), 0)
        self.assertIs(stack.is_empty(), True)
        self.assertIs(stack.is_full(), False)

    def test_lifo_order(self) -> None:
        stack = Stack(3)
        for item in ("A", "B", "C"):
            stack.push(item)
        self.assertEqual(stack.pop(), "C")
        self.assertEqual(stack.pop(), "B")
        self.assertEqual(stack.pop(), "A")

    def test_peek_returns_top_without_removing(self) -> None:
        stack = Stack(2)
        stack.push("A")
        stack.push("B")
        self.assertEqual(stack.peek(), "B")
        self.assertEqual(stack.size(), 2)

    def test_pop_empty_raises_index_error(self) -> None:
        stack = Stack(2)
        with self.assertRaises(IndexError):
            stack.pop()

    def test_push_full_raises_overflow_error(self) -> None:
        stack = Stack(1)
        stack.push("A")
        with self.assertRaises(OverflowError):
            stack.push("B")

    def test_size_and_flags_after_mixed_operations(self) -> None:
        stack = Stack(1)
        stack.push("A")
        self.assertIs(stack.is_full(), True)
        stack.pop()
        self.assertIs(stack.is_empty(), True)
        stack.push("B")
        self.assertEqual(stack.size(), 1)

    def test_clear_empties_stack_for_reuse(self) -> None:
        stack = Stack(2)
        stack.push("A")
        stack.push("B")
        stack.clear()
        self.assertIs(stack.is_empty(), True)
        self.assertIsNone(stack.peek())
        stack.push("C")
        self.assertEqual(stack.pop(), "C")

    def test_to_list_is_bottom_to_top_and_iteration_is_top_down(self) -> None:
        stack = Stack(3)
        stack.push("A")
        stack.push("B")
        self.assertEqual(stack.to_list(), ["A", "B"])
        self.assertEqual(list(stack), ["B", "A"])

    def test_invalid_capacity_raises_value_error(self) -> None:
        for capacity in (0, -1):
            with self.subTest(capacity=capacity):
                with self.assertRaises(ValueError):
                    Stack(capacity)

    def test_composition_works_when_backing_array_is_full(self) -> None:
        stack = Stack(2)
        stack.push("A")
        stack.push("B")
        self.assertIs(stack.is_full(), True)
        self.assertEqual(stack.pop(), "B")
        stack.push("C")
        self.assertEqual(stack.to_list(), ["A", "C"])


if __name__ == "__main__":
    unittest.main()

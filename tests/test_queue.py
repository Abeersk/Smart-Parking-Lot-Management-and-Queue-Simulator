"""Unit tests for the manual circular Queue using unittest."""

import unittest

from parking.data_structures.queue import Queue


class QueueTests(unittest.TestCase):
    """Tests for FIFO order, wrap-around, errors and remove."""

    def test_new_queue_is_empty(self) -> None:
        queue = Queue(3)
        self.assertEqual(queue.capacity(), 3)
        self.assertEqual(queue.size(), 0)
        self.assertEqual(len(queue), 0)
        self.assertIs(queue.is_empty(), True)
        self.assertIs(queue.is_full(), False)

    def test_fifo_order(self) -> None:
        queue = Queue(3)
        for item in ("A", "B", "C"):
            queue.enqueue(item)
        self.assertEqual(queue.dequeue(), "A")
        self.assertEqual(queue.dequeue(), "B")
        self.assertEqual(queue.dequeue(), "C")

    def test_peek_returns_front_without_removing(self) -> None:
        queue = Queue(2)
        queue.enqueue("A")
        queue.enqueue("B")
        self.assertEqual(queue.peek(), "A")
        self.assertEqual(queue.size(), 2)

    def test_dequeue_empty_raises_index_error(self) -> None:
        queue = Queue(2)
        with self.assertRaises(IndexError):
            queue.dequeue()

    def test_enqueue_full_raises_overflow_error(self) -> None:
        queue = Queue(1)
        queue.enqueue("A")
        with self.assertRaises(OverflowError):
            queue.enqueue("B")

    def test_size_and_flags_after_mixed_operations(self) -> None:
        queue = Queue(1)
        queue.enqueue("A")
        self.assertIs(queue.is_full(), True)
        queue.dequeue()
        self.assertIs(queue.is_empty(), True)
        queue.enqueue("B")
        self.assertEqual(queue.size(), 1)

    def test_wrap_around_keeps_fifo_order(self) -> None:
        # Fill the circular buffer, empty half of it, then add more items.
        queue = Queue(3)
        queue.enqueue("A")
        queue.enqueue("B")
        queue.enqueue("C")
        self.assertEqual(queue.dequeue(), "A")
        self.assertEqual(queue.dequeue(), "B")
        queue.enqueue("D")
        queue.enqueue("E")
        self.assertEqual(queue.to_list(), ["C", "D", "E"])

    def test_to_list_and_iteration_match(self) -> None:
        queue = Queue(3)
        queue.enqueue("A")
        queue.enqueue("B")
        self.assertEqual(queue.to_list(), ["A", "B"])
        self.assertEqual(list(queue), ["A", "B"])

    def test_clear_resets_queue_for_reuse(self) -> None:
        queue = Queue(2)
        queue.enqueue("A")
        queue.clear()
        self.assertIs(queue.is_empty(), True)
        self.assertIsNone(queue.peek())
        queue.enqueue("B")
        self.assertEqual(queue.dequeue(), "B")

    def test_remove_keeps_fifo_order(self) -> None:
        queue = Queue(4)
        for item in ("A", "B", "C"):
            queue.enqueue(item)

        self.assertIs(queue.remove("B"), True)
        self.assertEqual(queue.to_list(), ["A", "C"])
        self.assertEqual(queue.dequeue(), "A")

    def test_remove_missing_item_returns_false(self) -> None:
        queue = Queue(2)
        queue.enqueue("A")
        self.assertIs(queue.remove("Z"), False)
        self.assertEqual(queue.to_list(), ["A"])

    def test_remove_after_wrap_around_works(self) -> None:
        queue = Queue(3)
        queue.enqueue("A")
        queue.enqueue("B")
        queue.enqueue("C")
        queue.dequeue()
        queue.enqueue("D")   # buffer has wrapped around

        self.assertIs(queue.remove("C"), True)
        self.assertEqual(queue.to_list(), ["B", "D"])

    def test_remove_only_the_first_duplicate(self) -> None:
        queue = Queue(3)
        queue.enqueue("A")
        queue.enqueue("A")
        queue.remove("A")
        self.assertEqual(queue.to_list(), ["A"])

    def test_invalid_capacity_raises_value_error(self) -> None:
        for capacity in (0, -1):
            with self.subTest(capacity=capacity):
                with self.assertRaises(ValueError):
                    Queue(capacity)


if __name__ == "__main__":
    unittest.main()

"""Unit tests for the LinkedList-backed activity log using unittest."""

import unittest

from parking.services.activity_log import ActivityLog


class ActivityLogTests(unittest.TestCase):
    """Tests for the newest-first activity log."""

    def test_new_log_is_empty(self) -> None:
        log = ActivityLog()
        self.assertEqual(log.size(), 0)
        self.assertEqual(log.recent(), [])

    def test_add_puts_the_newest_entry_first(self) -> None:
        log = ActivityLog()
        log.add("first action")
        log.add("second action")

        entries = log.recent()
        self.assertEqual(len(entries), 2)
        self.assertIn("second action", entries[0])
        self.assertIn("first action", entries[1])

    def test_recent_respects_the_limit(self) -> None:
        log = ActivityLog()
        for number in range(5):
            log.add(f"action {number}")

        self.assertEqual(len(log.recent(limit=2)), 2)
        self.assertEqual(log.recent(limit=0), [])

    def test_clear_removes_every_entry(self) -> None:
        log = ActivityLog()
        log.add("action")
        log.clear()

        self.assertEqual(log.size(), 0)
        self.assertEqual(log.recent(), [])


if __name__ == "__main__":
    unittest.main()

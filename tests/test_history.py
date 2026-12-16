"""Unit tests for the LinkedList-backed parking history using unittest."""

import unittest
from datetime import datetime, timedelta

from parking.models import ParkingSession
from parking.services.parking_history import ParkingHistory


def make_session(plate: str, fee: int = 50) -> ParkingSession:
    entry = datetime(2026, 12, 15, 10, 0)
    return ParkingSession(
        plate=plate,
        vehicle_type="Car",
        slot_number=1,
        entry_time=entry,
        exit_time=entry + timedelta(minutes=60),
        fee=fee,
    )


class ParkingHistoryTests(unittest.TestCase):
    """Tests for add, newest-first order, search, remove and clear."""

    def test_new_history_is_empty(self) -> None:
        history = ParkingHistory()
        self.assertEqual(history.size(), 0)
        self.assertEqual(len(history), 0)
        self.assertEqual(history.all(), [])

    def test_add_keeps_the_newest_session_first(self) -> None:
        history = ParkingHistory()
        first = make_session("AAA-111")
        second = make_session("BBB-222")
        history.add(first)
        history.add(second)

        self.assertEqual(history.all(), [second, first])

    def test_find_returns_every_session_for_a_plate(self) -> None:
        history = ParkingHistory()
        first = make_session("AAA-111")
        second = make_session("AAA-111")
        other = make_session("BBB-222")
        for session in (first, second, other):
            history.add(session)

        matches = history.find("AAA-111")
        self.assertEqual(len(matches), 2)
        self.assertTrue(all(session.plate == "AAA-111" for session in matches))

    def test_remove_deletes_one_record(self) -> None:
        history = ParkingHistory()
        session = make_session("AAA-111")
        history.add(session)

        self.assertIs(history.remove(session), True)
        self.assertEqual(history.size(), 0)

    def test_remove_missing_record_returns_false(self) -> None:
        history = ParkingHistory()
        self.assertIs(history.remove(make_session("AAA-111")), False)

    def test_clear_empties_the_history(self) -> None:
        history = ParkingHistory()
        history.add(make_session("AAA-111"))
        history.clear()

        self.assertEqual(history.size(), 0)
        self.assertEqual(history.all(), [])


if __name__ == "__main__":
    unittest.main()

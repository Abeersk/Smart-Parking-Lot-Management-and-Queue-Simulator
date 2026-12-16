"""Unit tests for the ParkingLot business logic using unittest.

The fake clock makes time-based fees deterministic.
"""

import unittest
from datetime import datetime, timedelta

from parking import config
from parking.data_structures.array import Array
from parking.data_structures.linked_list import LinkedList
from parking.data_structures.queue import Queue
from parking.data_structures.stack import Stack
from parking.services.parking_lot import ParkingLot


class FakeClock:
    """A controllable clock; calling it returns the current fake time."""

    def __init__(self, start: datetime = datetime(2026, 12, 15, 10, 0)) -> None:
        self.current = start

    def __call__(self) -> datetime:
        return self.current

    def advance(self, minutes: int) -> None:
        self.current += timedelta(minutes=minutes)


class ParkingLotTests(unittest.TestCase):
    """Tests for check-in, queueing, checkout, undo, history and stats."""

    def test_new_lot_is_empty(self) -> None:
        lot = ParkingLot(capacity=4)

        self.assertEqual(
            lot.stats(),
            {
                "capacity": 4,
                "occupied": 0,
                "free": 4,
                "waiting": 0,
                "revenue": 0,
                "check_ins": 0,
                "check_outs": 0,
                "history": 0,
            },
        )
        slots = lot.slots_snapshot()
        self.assertEqual([slot["number"] for slot in slots], [1, 2, 3, 4])
        self.assertTrue(all(slot["is_free"] for slot in slots))
        self.assertEqual(lot.waiting_snapshot(), [])
        self.assertEqual(lot.history_snapshot(), [])

    def test_check_in_parks_in_the_first_free_slot(self) -> None:
        lot = ParkingLot(capacity=3)
        result = lot.check_in("abc-123", "Car")

        self.assertIs(result.ok, True)
        self.assertEqual(result.message, "ABC-123 parked in slot 1.")
        self.assertEqual(result.data.slot_number, 1)
        self.assertEqual(lot.stats()["occupied"], 1)

        slot = lot.slots_snapshot()[0]
        self.assertIs(slot["is_free"], False)
        self.assertEqual(slot["plate"], "ABC-123")

    def test_check_in_uses_the_next_free_slots(self) -> None:
        lot = ParkingLot(capacity=3)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")

        self.assertEqual(lot.find_parked("AAA-111").slot_number, 1)
        self.assertEqual(lot.find_parked("BBB-222").slot_number, 2)

    def test_check_in_normalises_the_plate(self) -> None:
        lot = ParkingLot(capacity=2)
        lot.check_in("  abc-123 ", "Car")

        self.assertIsNotNone(lot.find_parked("ABC-123"))
        self.assertEqual(lot.slots_snapshot()[0]["plate"], "ABC-123")

    def test_duplicate_parked_plate_is_rejected(self) -> None:
        lot = ParkingLot(capacity=2)
        lot.check_in("ABC-123", "Car")

        result = lot.check_in("abc-123", "Bike")
        self.assertIs(result.ok, False)
        self.assertIn("already parked", result.message)
        self.assertEqual(lot.stats()["occupied"], 1)
        self.assertEqual(lot.stats()["check_ins"], 1)

    def test_duplicate_waiting_plate_is_rejected(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Car")

        result = lot.check_in("bbb-222", "Bike")
        self.assertIs(result.ok, False)
        self.assertIn("already waiting", result.message)
        self.assertEqual(lot.stats()["waiting"], 1)

    def test_empty_plate_has_a_clear_message(self) -> None:
        lot = ParkingLot(capacity=2)
        result = lot.check_in("   ", "Car")

        self.assertIs(result.ok, False)
        self.assertIn("empty", result.message.lower())

    def test_invalid_plates_are_rejected(self) -> None:
        plates = ["", "A", "---", "TOO-LONG-PLATE-9", "BAD PLATE", "BAD@PLATE", None]
        for plate in plates:
            with self.subTest(plate=plate):
                lot = ParkingLot(capacity=2)
                result = lot.check_in(plate, "Car")

                self.assertIs(result.ok, False)
                self.assertEqual(lot.stats()["occupied"], 0)
                self.assertEqual(lot.stats()["check_ins"], 0)

    def test_unknown_vehicle_types_are_rejected(self) -> None:
        for vehicle_type in ("Bus", "", None):
            with self.subTest(vehicle_type=vehicle_type):
                lot = ParkingLot(capacity=2)
                result = lot.check_in("ABC-123", vehicle_type)

                self.assertIs(result.ok, False)
                self.assertIn("Unknown vehicle type", result.message)

    def test_full_lot_queues_the_vehicle(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")

        result = lot.check_in("BBB-222", "Bike")
        self.assertIs(result.ok, True)
        self.assertIn("waiting at position 1", result.message)
        self.assertEqual(lot.stats()["waiting"], 1)
        self.assertEqual(lot.waiting_snapshot()[0]["plate"], "BBB-222")

    def test_full_lot_and_full_queue_reject_the_vehicle(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")

        for number in range(config.MAX_WAITING):
            self.assertIs(lot.check_in(f"W-{number:02d}", "Car").ok, True)

        result = lot.check_in("NOPE-1", "Car")
        self.assertIs(result.ok, False)
        self.assertIn("full", result.message.lower())
        self.assertEqual(lot.stats()["waiting"], config.MAX_WAITING)

    def test_search_finds_parked_waiting_and_missing_vehicles(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")

        parked = lot.search("aaa-111")
        self.assertIs(parked.ok, True)
        self.assertEqual(parked.data["status"], "parked")
        self.assertIn("slot 1", parked.message)

        waiting = lot.search("BBB-222")
        self.assertIs(waiting.ok, True)
        self.assertEqual(waiting.data["status"], "waiting")
        self.assertEqual(waiting.data["position"], 1)

        missing = lot.search("ZZZ-999")
        self.assertIs(missing.ok, False)
        self.assertEqual(missing.data["status"], "not_found")

    def test_check_out_charges_for_real_time_and_frees_the_slot(self) -> None:
        clock = FakeClock()
        lot = ParkingLot(capacity=2, clock=clock)
        lot.check_in("ABC-123", "Car")
        clock.advance(90)

        result = lot.check_out("ABC-123")
        self.assertIs(result.ok, True)
        self.assertEqual(result.data["fee"], 100)
        self.assertIn("Rs. 100", result.message)

        stats = lot.stats()
        self.assertEqual(stats["occupied"], 0)
        self.assertEqual(stats["free"], 2)
        self.assertEqual(stats["revenue"], 100)
        self.assertEqual(stats["check_outs"], 1)
        self.assertIs(lot.slots_snapshot()[0]["is_free"], True)

    def test_check_out_with_manual_minutes(self) -> None:
        lot = ParkingLot(capacity=2)
        lot.check_in("ABC-123", "Car")

        result = lot.check_out("ABC-123", minutes=61)
        self.assertIs(result.ok, True)
        self.assertEqual(result.data["fee"], 100)

        session = result.data["session"]
        self.assertEqual(
            session.exit_time - session.entry_time, timedelta(minutes=61)
        )

    def test_check_out_rejects_waiting_and_unknown_plates(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Car")

        waiting = lot.check_out("BBB-222")
        self.assertIs(waiting.ok, False)
        self.assertIn("still waiting", waiting.message)

        unknown = lot.check_out("ZZZ-999")
        self.assertIs(unknown.ok, False)
        self.assertIn("not parked", unknown.message)

    def test_check_out_rejects_non_integer_minutes(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")

        for minutes in ("60", 1.5):
            with self.subTest(minutes=minutes):
                result = lot.check_out("AAA-111", minutes=minutes)
                self.assertIs(result.ok, False)
                self.assertIn("whole number", result.message)
                self.assertIsNotNone(lot.find_parked("AAA-111"))

    def test_check_out_promotes_the_front_waiting_vehicle(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        lot.check_in("CCC-333", "Truck")

        result = lot.check_out("AAA-111", minutes=60)
        self.assertIs(result.ok, True)
        self.assertEqual(result.data["promoted"], True)
        self.assertIn("BBB-222", result.message)
        self.assertEqual(lot.find_parked("BBB-222").slot_number, 1)
        self.assertEqual(lot.stats()["waiting"], 1)
        self.assertEqual(lot.waiting_snapshot()[0]["plate"], "CCC-333")

    def test_promoted_vehicle_keeps_its_original_entry_time(self) -> None:
        clock = FakeClock()
        lot = ParkingLot(capacity=1, clock=clock)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        clock.advance(30)

        lot.check_out("AAA-111")
        ticket = lot.find_parked("BBB-222")
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.vehicle.entry_time, datetime(2026, 12, 15, 10, 0))

        clock.advance(30)
        result = lot.check_out("BBB-222")
        self.assertEqual(result.data["fee"], 20)

    def test_check_out_saves_a_complete_history_session(self) -> None:
        clock = FakeClock()
        lot = ParkingLot(capacity=2, clock=clock)
        lot.check_in("ABC-123", "Car")
        clock.advance(30)
        lot.check_out("ABC-123")

        self.assertEqual(lot.history.size(), 1)
        session = lot.history.all()[0]
        self.assertEqual(session.plate, "ABC-123")
        self.assertEqual(session.slot_number, 1)
        self.assertEqual(session.entry_time, datetime(2026, 12, 15, 10, 0))
        self.assertEqual(session.exit_time, datetime(2026, 12, 15, 10, 30))
        self.assertEqual(session.fee, 50)

        snapshot = lot.history_snapshot()[0]
        self.assertIsInstance(snapshot, dict)
        self.assertEqual(snapshot["fee"], 50)

    def test_history_can_be_searched_and_deleted(self) -> None:
        lot = ParkingLot(capacity=2)
        lot.check_in("AAA-111", "Car")
        lot.check_out("AAA-111", minutes=60)
        lot.check_in("BBB-222", "Bike")
        lot.check_out("BBB-222", minutes=60)

        self.assertEqual(len(lot.find_history("aaa-111")), 1)
        session = lot.find_history("AAA-111")[0]

        result = lot.delete_history_record(session)
        self.assertIs(result.ok, True)
        self.assertEqual(lot.stats()["history"], 1)

        again = lot.delete_history_record(session)
        self.assertIs(again.ok, False)

    def test_undo_removes_the_last_parked_registration(self) -> None:
        lot = ParkingLot(capacity=3)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")

        result = lot.undo_last_check_in()
        self.assertIs(result.ok, True)
        self.assertIn("BBB-222", result.message)
        self.assertIsNone(lot.find_parked("BBB-222"))
        self.assertEqual(lot.stats()["occupied"], 1)
        self.assertEqual(lot.stats()["check_ins"], 1)
        self.assertIs(lot.slots_snapshot()[1]["is_free"], True)

    def test_undo_removes_the_last_queued_registration(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        lot.check_in("CCC-333", "Truck")

        result = lot.undo_last_check_in()
        self.assertIs(result.ok, True)
        self.assertIn("waiting queue", result.message)
        self.assertEqual(
            [item["plate"] for item in lot.waiting_snapshot()], ["BBB-222"]
        )
        self.assertEqual(lot.stats()["waiting"], 1)
        self.assertEqual(lot.stats()["check_ins"], 2)

    def test_undo_after_an_exit_is_rejected_without_changing_state(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_out("AAA-111", minutes=60)

        result = lot.undo_last_check_in()
        self.assertIs(result.ok, False)
        self.assertIn("already exited", result.message)

        stats = lot.stats()
        self.assertEqual(stats["revenue"], 50)
        self.assertEqual(stats["history"], 1)
        self.assertEqual(stats["check_ins"], 1)
        self.assertEqual(stats["occupied"], 0)

        # The outdated entry was discarded, so nothing is left to undo.
        self.assertIs(lot.undo_last_check_in().ok, False)
        self.assertEqual(lot.stats()["revenue"], 50)

    def test_undo_cancels_a_promoted_vehicle(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        lot.check_out("AAA-111", minutes=60)   # BBB-222 promoted into slot 1

        self.assertIsNotNone(lot.find_parked("BBB-222"))

        result = lot.undo_last_check_in()
        self.assertIs(result.ok, True)
        self.assertIsNone(lot.find_parked("BBB-222"))
        self.assertEqual(lot.stats()["occupied"], 0)
        self.assertEqual(lot.stats()["check_ins"], 1)

    def test_undo_with_empty_stack_is_rejected(self) -> None:
        lot = ParkingLot(capacity=2)
        result = lot.undo_last_check_in()

        self.assertIs(result.ok, False)
        self.assertIn("Nothing to undo", result.message)

    def test_undo_does_not_remove_a_newer_registration_with_the_same_plate(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_out("AAA-111", minutes=60)
        lot.check_in("AAA-111", "Car")   # same plate, new registration

        # The first undo cancels the new registration.
        self.assertIs(lot.undo_last_check_in().ok, True)
        self.assertIsNone(lot.find_parked("AAA-111"))
        self.assertEqual(lot.stats()["occupied"], 0)

        # The old entry is outdated and must not touch anything.
        result = lot.undo_last_check_in()
        self.assertIs(result.ok, False)
        self.assertEqual(lot.stats()["occupied"], 0)
        self.assertEqual(lot.stats()["check_ins"], 1)

    def test_undo_stack_does_not_overflow_after_many_check_ins(self) -> None:
        lot = ParkingLot(capacity=2)
        self.assertIs(lot.check_in("KEEP-1", "Car").ok, True)

        # Park and release a second slot many times so outdated undo entries
        # fill the stack while KEEP-1 is still active.
        for number in range(config.UNDO_CAPACITY - 1):
            plate = f"T-{number:03d}"
            self.assertIs(lot.check_in(plate, "Car").ok, True)
            self.assertIs(lot.check_out(plate, minutes=60).ok, True)

        self.assertEqual(lot.undo_snapshot()["size"], config.UNDO_CAPACITY)

        result = lot.check_in("NEW-1", "Car")
        self.assertIs(result.ok, True)
        self.assertIsNotNone(lot.find_parked("NEW-1"))
        self.assertLessEqual(
            lot.undo_snapshot()["size"], config.UNDO_CAPACITY
        )

        # Pruning kept the active registration, so both undo steps still work.
        self.assertIs(lot.undo_last_check_in().ok, True)
        self.assertIsNone(lot.find_parked("NEW-1"))
        self.assertIs(lot.undo_last_check_in().ok, True)
        self.assertIsNone(lot.find_parked("KEEP-1"))

    def test_stats_stay_accurate_after_mixed_actions(self) -> None:
        lot = ParkingLot(capacity=2)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        lot.check_in("CCC-333", "Truck")   # waiting

        lot.check_out("AAA-111", minutes=60)   # CCC promoted into slot 1
        stats = lot.stats()
        self.assertEqual(stats["occupied"], 2)
        self.assertEqual(stats["free"], 0)
        self.assertEqual(stats["waiting"], 0)
        self.assertEqual(stats["revenue"], 50)
        self.assertEqual(stats["check_ins"], 3)
        self.assertEqual(stats["check_outs"], 1)
        self.assertEqual(stats["history"], 1)

        lot.undo_last_check_in()   # cancels CCC, the promoted vehicle
        stats = lot.stats()
        self.assertEqual(stats["occupied"], 1)
        self.assertEqual(stats["free"], 1)
        self.assertEqual(stats["waiting"], 0)
        self.assertEqual(stats["revenue"], 50)
        self.assertEqual(stats["check_ins"], 2)
        self.assertEqual(stats["history"], 1)

    def test_reset_clears_everything(self) -> None:
        lot = ParkingLot(capacity=2)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        lot.check_in("CCC-333", "Truck")
        lot.check_out("AAA-111", minutes=60)

        lot.reset()
        stats = lot.stats()
        self.assertEqual(stats["occupied"], 0)
        self.assertEqual(stats["free"], 2)
        self.assertEqual(stats["waiting"], 0)
        self.assertEqual(stats["revenue"], 0)
        self.assertEqual(stats["check_ins"], 0)
        self.assertEqual(stats["check_outs"], 0)
        self.assertEqual(stats["history"], 0)
        self.assertEqual(lot.history.all(), [])
        self.assertEqual(lot.activity_snapshot(), [])
        self.assertIs(lot.undo_last_check_in().ok, False)

    def test_plate_can_be_reused_after_the_vehicle_exits(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_out("AAA-111", minutes=60)

        result = lot.check_in("AAA-111", "Car")
        self.assertIs(result.ok, True)
        self.assertEqual(lot.stats()["occupied"], 1)
        self.assertEqual(lot.stats()["history"], 1)

    def test_negative_manual_minutes_are_rejected(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")

        result = lot.check_out("AAA-111", minutes=-5)
        self.assertIs(result.ok, False)
        self.assertIsNotNone(lot.find_parked("AAA-111"))
        self.assertEqual(lot.stats()["revenue"], 0)

    def test_snapshots_return_plain_dicts(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        lot.check_out("AAA-111", minutes=60)

        self.assertTrue(all(isinstance(item, dict) for item in lot.slots_snapshot()))
        self.assertTrue(all(isinstance(item, dict) for item in lot.waiting_snapshot()))
        self.assertTrue(all(isinstance(item, dict) for item in lot.history_snapshot()))

    def test_deleting_history_does_not_change_revenue(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_out("AAA-111", minutes=60)
        session = lot.history.all()[0]

        lot.delete_history_record(session)
        self.assertEqual(lot.stats()["revenue"], 50)
        self.assertEqual(lot.stats()["history"], 0)

    def test_actions_are_recorded_in_the_activity_log(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_out("AAA-111", minutes=60)

        entries = lot.activity_snapshot()
        self.assertTrue(any("parked" in entry for entry in entries))
        self.assertTrue(any("left slot" in entry for entry in entries))

    def test_visualizer_snapshots_expose_the_active_structures(self) -> None:
        lot = ParkingLot(capacity=1)
        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        lot.check_out("AAA-111", minutes=60)   # BBB-222 is promoted

        records = lot.history_records()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].plate, "AAA-111")

        undo = lot.undo_snapshot()
        self.assertEqual(undo["capacity"], config.UNDO_CAPACITY)
        self.assertEqual(undo["size"], 2)
        self.assertEqual(
            undo["entries"][0],
            {
                "plate": "BBB-222",
                "vehicle_type": "Bike",
                "state": "parked",
            },
        )
        self.assertEqual(undo["entries"][1]["state"], "left")

    def test_lot_uses_all_four_manual_data_structures(self) -> None:
        lot = ParkingLot(capacity=1)

        self.assertIsInstance(lot._slots, Array)
        self.assertIsInstance(lot._waiting, Queue)
        self.assertIsInstance(lot._undo, Stack)
        self.assertIsInstance(lot.history._records, LinkedList)
        self.assertIsInstance(lot.log._entries, LinkedList)

        lot.check_in("AAA-111", "Car")
        lot.check_in("BBB-222", "Bike")
        self.assertEqual(lot._slots.count_filled(), 1)
        self.assertEqual(lot._waiting.size(), 1)
        self.assertEqual(lot._undo.size(), 2)

        lot.check_out("AAA-111", minutes=60)
        self.assertEqual(lot.history._records.size(), 1)
        self.assertGreater(lot.log._entries.size(), 0)

    def test_capacity_must_be_positive(self) -> None:
        for capacity in (0, -3):
            with self.subTest(capacity=capacity):
                with self.assertRaises(ValueError):
                    ParkingLot(capacity=capacity)


if __name__ == "__main__":
    unittest.main()

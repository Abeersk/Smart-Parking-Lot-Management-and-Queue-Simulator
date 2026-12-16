"""Unit tests for the plain data models using unittest."""

import unittest
from datetime import datetime

from parking.models import OperationResult, Vehicle


class ModelTests(unittest.TestCase):
    """Tests for the small data-only model classes."""

    def test_vehicle_stores_registration_type_and_entry_time(self) -> None:
        moment = datetime(2026, 12, 15, 10, 30)
        vehicle = Vehicle("ABC-123", "Car", moment)
        self.assertEqual(vehicle.plate, "ABC-123")
        self.assertEqual(vehicle.vehicle_type, "Car")
        self.assertEqual(vehicle.entry_time, moment)

    def test_vehicle_entry_time_defaults_to_now(self) -> None:
        before = datetime.now()
        vehicle = Vehicle("XYZ-789", "Bike")
        after = datetime.now()
        self.assertTrue(before <= vehicle.entry_time <= after)

    def test_vehicles_are_independent_objects(self) -> None:
        first = Vehicle("AAA-111", "Car")
        second = Vehicle("BBB-222", "Truck")
        self.assertNotEqual(first.plate, second.plate)
        self.assertNotEqual(first.vehicle_type, second.vehicle_type)

    def test_operation_result_defaults(self) -> None:
        result = OperationResult(ok=True, message="Parked")
        self.assertIs(result.ok, True)
        self.assertEqual(result.message, "Parked")
        self.assertIsNone(result.data)


if __name__ == "__main__":
    unittest.main()

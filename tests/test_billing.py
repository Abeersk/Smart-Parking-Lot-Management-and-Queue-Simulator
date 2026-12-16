"""Unit tests for fee calculation using unittest."""

import unittest

from parking.services.billing import calculate_fee, format_money


class BillingTests(unittest.TestCase):
    """Tests for hourly rounding, rates and formatting."""

    def test_car_fee_rounds_up_to_whole_hours(self) -> None:
        cases = [
            (0, 50),
            (1, 50),
            (59, 50),
            (60, 50),
            (61, 100),
            (120, 100),
            (121, 150),
        ]
        for minutes, expected in cases:
            with self.subTest(minutes=minutes):
                self.assertEqual(calculate_fee("Car", minutes), expected)

    def test_each_vehicle_type_uses_its_own_rate(self) -> None:
        self.assertEqual(calculate_fee("Bike", 60), 20)
        self.assertEqual(calculate_fee("Car", 60), 50)
        self.assertEqual(calculate_fee("Truck", 60), 80)

    def test_unknown_vehicle_type_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            calculate_fee("Bus", 60)

    def test_negative_minutes_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            calculate_fee("Car", -1)

    def test_format_money_uses_configured_currency(self) -> None:
        self.assertEqual(format_money(50), "Rs. 50")


if __name__ == "__main__":
    unittest.main()

"""Structural checks for the project skeleton using unittest.

The tests make sure the constants agree, every core module imports, and the
layers keep their one-way dependencies.
"""

import importlib
import unittest
from pathlib import Path

from parking import config

CORE_MODULES = (
    "parking.config",
    "parking.models",
    "parking.data_structures",
    "parking.data_structures.array",
    "parking.data_structures.queue",
    "parking.data_structures.linked_list",
    "parking.data_structures.stack",
    "parking.services",
    "parking.services.billing",
    "parking.services.activity_log",
    "parking.services.parking_history",
    "parking.services.parking_lot",
)


class SmokeTests(unittest.TestCase):
    """Tests for configuration, imports and dependency direction."""

    def test_capacity_matches_grid(self) -> None:
        self.assertEqual(
            config.LOT_CAPACITY, config.GRID_ROWS * config.GRID_COLS
        )

    def test_every_vehicle_type_has_a_rate(self) -> None:
        self.assertEqual(
            set(config.VEHICLE_TYPES), set(config.RATES_PER_HOUR)
        )
        self.assertTrue(
            all(rate > 0 for rate in config.RATES_PER_HOUR.values())
        )

    def test_minimum_billing_is_one_hour(self) -> None:
        self.assertEqual(config.MIN_BILLED_MINUTES, 60)

    def test_core_modules_import(self) -> None:
        for module_name in CORE_MODULES:
            with self.subTest(module_name=module_name):
                self.assertIsNotNone(importlib.import_module(module_name))

    def test_services_do_not_import_gui(self) -> None:
        """The logic layer must stay usable without CustomTkinter."""
        package_root = Path(__file__).resolve().parent.parent / "parking"
        for folder in ("data_structures", "services"):
            for path in (package_root / folder).glob("*.py"):
                for line in path.read_text(encoding="utf-8").splitlines():
                    stripped = line.strip()
                    if not stripped.startswith(("import ", "from ")):
                        continue
                    with self.subTest(file=path.name, line=stripped):
                        self.assertNotIn("parking.gui", stripped)
                        self.assertNotIn("customtkinter", stripped)

    def test_data_structures_do_not_import_services(self) -> None:
        package_root = Path(__file__).resolve().parent.parent / "parking"
        for path in (package_root / "data_structures").glob("*.py"):
            for line in path.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not stripped.startswith(("import ", "from ")):
                    continue
                with self.subTest(file=path.name, line=stripped):
                    self.assertNotIn("parking.services", stripped)

    def test_data_structures_do_not_use_collections(self) -> None:
        package_root = Path(__file__).resolve().parent.parent / "parking"
        for path in (package_root / "data_structures").glob("*.py"):
            source = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                self.assertNotIn("collections", source)
                self.assertNotIn("queue.Queue", source)
                self.assertNotIn("heapq", source)


if __name__ == "__main__":
    unittest.main()

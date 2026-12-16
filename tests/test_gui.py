"""Tests for the GUI helpers, module wiring and live refresh using unittest.

Most tests never open a window. The integration test creates a hidden window
and skips itself when no Tk display is available.
"""

import importlib
import tkinter as tk
import unittest
from datetime import datetime
from pathlib import Path

import customtkinter as ctk

from parking import config
from parking.gui import theme

GUI_MODULES = (
    "parking.gui.theme",
    "parking.gui.panels",
    "parking.gui.dashboard",
    "parking.gui.registration",
    "parking.gui.waiting_queue",
    "parking.gui.history",
    "parking.gui.visualizer",
    "parking.gui.app",
)


def widget_texts(widget) -> list:
    """Return the text of every CTkLabel below ``widget``."""
    texts = []
    for child in widget.winfo_children():
        if isinstance(child, ctk.CTkLabel):
            texts.append(child.cget("text"))
        texts.extend(widget_texts(child))
    return texts


class GuiWiringTests(unittest.TestCase):
    """Tests that run without creating a window."""

    def test_format_clock(self) -> None:
        self.assertEqual(theme.format_clock(None), "—")
        self.assertEqual(
            theme.format_clock(datetime(2026, 12, 15, 9, 5)), "09:05"
        )

    def test_format_stamp(self) -> None:
        self.assertEqual(theme.format_stamp(None), "—")
        self.assertEqual(
            theme.format_stamp(datetime(2026, 12, 15, 9, 5)),
            "15 Dec 09:05",
        )

    def test_gui_modules_import_without_opening_a_window(self) -> None:
        for module_name in GUI_MODULES:
            with self.subTest(module_name=module_name):
                self.assertIsNotNone(importlib.import_module(module_name))

    def test_app_is_a_customtkinter_window(self) -> None:
        from parking.gui.app import ParkingApp

        self.assertTrue(issubclass(ParkingApp, ctk.CTk))

    def test_sidebar_has_five_named_pages(self) -> None:
        from parking.gui import app

        names = [item[0] for item in app.NAV_ITEMS]
        self.assertEqual(
            names,
            [
                "Dashboard",
                "Vehicle Registration",
                "Waiting Queue",
                "Parking History",
                "Data Structures",
            ],
        )
        page_classes = [item[2] for item in app.NAV_ITEMS]
        self.assertEqual(len(set(page_classes)), len(page_classes))

    def test_gui_does_not_use_data_structures_directly(self) -> None:
        for module_name in GUI_MODULES:
            with self.subTest(module_name=module_name):
                module = importlib.import_module(module_name)
                source = Path(module.__file__).read_text(encoding="utf-8")
                self.assertNotIn("data_structures", source)


class GuiIntegrationTests(unittest.TestCase):
    """Hidden-window check that pages refresh together after actions."""

    def test_dashboard_queue_history_and_visualizer_stay_in_sync(self) -> None:
        try:
            from parking.gui.app import ParkingApp

            app = ParkingApp()
        except tk.TclError as error:
            self.skipTest(f"Tk display not available: {error}")

        app.withdraw()
        self.addCleanup(app.destroy)

        dashboard = app._pages["Dashboard"]
        visualizer = app._pages["Data Structures"]
        queue_page = app._pages["Waiting Queue"]
        history_page = app._pages["Parking History"]

        result = app.lot.check_in("ABC-123", "Car")
        app.handle_result(result)

        self.assertEqual(app._status_label.cget("text"), result.message)
        self.assertEqual(
            dashboard.stat_cards["occupied"]._value.cget("text"), "1"
        )
        self.assertEqual(
            dashboard.stat_cards["available"]._value.cget("text"), "19"
        )
        self.assertEqual(dashboard.slot_widgets[0][1].cget("text"), "ABC-123")
        self.assertEqual(visualizer.array_cells[0][1].cget("text"), "ABC-123")
        self.assertIn("filled 1 / 20", visualizer.array_info.cget("text"))

        for number in range(2, config.LOT_CAPACITY + 1):
            result = app.lot.check_in(f"CAR-{number:02d}", "Car")
            app.handle_result(result)

        result = app.lot.check_in("WAIT-01", "Bike")
        app.handle_result(result)

        self.assertEqual(
            dashboard.stat_cards["occupied"]._value.cget("text"), "20"
        )
        self.assertEqual(
            dashboard.stat_cards["waiting"]._value.cget("text"), "1"
        )
        queue_texts = "\n".join(widget_texts(queue_page.rows))
        self.assertIn("WAIT-01", queue_texts)
        self.assertIn("1 • next", queue_texts)
        visualizer_queue = "\n".join(widget_texts(visualizer.queue_box))
        self.assertIn("WAIT-01", visualizer_queue)
        self.assertIn("size 1 / 20", visualizer.queue_info.cget("text"))

        result = app.lot.check_out("ABC-123", 60)
        app.handle_result(result)

        self.assertIs(result.ok, True)
        self.assertEqual(dashboard.slot_widgets[0][1].cget("text"), "WAIT-01")
        self.assertEqual(visualizer.array_cells[0][1].cget("text"), "WAIT-01")
        self.assertEqual(
            dashboard.stat_cards["waiting"]._value.cget("text"), "0"
        )
        self.assertIn(
            "Queue is empty.",
            "\n".join(widget_texts(visualizer.queue_box)),
        )
        self.assertIn(
            "No vehicles are waiting.",
            "\n".join(widget_texts(queue_page.rows)),
        )
        self.assertIn(
            "ABC-123", "\n".join(widget_texts(history_page.rows))
        )
        self.assertIn(
            "ABC-123", "\n".join(widget_texts(visualizer.list_box))
        )
        self.assertIn("Rs. 50", dashboard.summary.cget("text"))

        session = app.lot.history_records()[0]
        result = app.lot.delete_history_record(session)
        app.handle_result(result)

        self.assertIn(
            "No completed sessions yet.",
            "\n".join(widget_texts(history_page.rows)),
        )
        self.assertIn(
            "No completed sessions yet.",
            "\n".join(widget_texts(visualizer.list_box)),
        )
        self.assertIn("Rs. 50", dashboard.summary.cget("text"))
        self.assertIn("History 0", dashboard.summary.cget("text"))

        result = app.lot.undo_last_check_in()
        app.handle_result(result)

        self.assertIs(result.ok, True)
        self.assertEqual(dashboard.slot_widgets[0][1].cget("text"), "FREE")
        self.assertEqual(visualizer.array_cells[0][1].cget("text"), "None")
        self.assertEqual(
            dashboard.stat_cards["occupied"]._value.cget("text"), "19"
        )
        self.assertEqual(
            dashboard.stat_cards["available"]._value.cget("text"), "1"
        )


if __name__ == "__main__":
    unittest.main()

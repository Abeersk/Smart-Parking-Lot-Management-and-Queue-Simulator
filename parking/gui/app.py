"""Main CustomTkinter window: sidebar navigation, pages and status bar.

``ParkingApp`` owns exactly one ``ParkingLot``. Pages only call its methods,
show ``result.message`` in the status bar, then ``refresh()`` re-reads every
snapshot so all five pages stay in sync automatically.
"""

import customtkinter as ctk

from parking import config
from parking.gui import theme
from parking.gui.dashboard import DashboardPage
from parking.gui.history import HistoryPage
from parking.gui.registration import RegistrationPage
from parking.gui.visualizer import VisualizerPage
from parking.gui.waiting_queue import WaitingQueuePage
from parking.models import OperationResult
from parking.services.parking_lot import ParkingLot

# name, icon, page class
NAV_ITEMS = (
    ("Dashboard", "▦", DashboardPage),
    ("Vehicle Registration", "🚗", RegistrationPage),
    ("Waiting Queue", "⏳", WaitingQueuePage),
    ("Parking History", "🕘", HistoryPage),
    ("Data Structures", "▤", VisualizerPage),
)


class ParkingApp(ctk.CTk):
    """The simulator window."""

    def __init__(self) -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        super().__init__(fg_color=theme.COLOR_BG)
        self.title(config.APP_TITLE)
        self.geometry(config.WINDOW_SIZE)
        self.minsize(*config.MIN_WINDOW_SIZE)

        self.lot = ParkingLot()
        self._pages = {}
        self._nav_buttons = {}

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content()
        self._build_statusbar()
        self.show_page("Dashboard")
        self.set_status("Ready — register a vehicle to begin.", None)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(
            self,
            fg_color=theme.COLOR_SIDEBAR,
            corner_radius=0,
            width=238,
        )
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=18, pady=(22, 26))

        ctk.CTkLabel(
            brand,
            text="P",
            width=42,
            height=42,
            corner_radius=10,
            fg_color=theme.COLOR_ACCENT,
            text_color="#ffffff",
            font=(theme.FONT_FAMILY, 22, "bold"),
        ).pack(side="left")

        names = ctk.CTkFrame(brand, fg_color="transparent")
        names.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(
            names,
            text="SmartPark",
            font=theme.FONT_LOGO,
            text_color=theme.COLOR_TEXT,
            anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            names,
            text="Lot & Queue Simulator",
            font=theme.FONT_TINY,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        ).pack(fill="x")

        ctk.CTkLabel(
            sidebar,
            text="MENU",
            font=theme.FONT_TINY,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        ).pack(fill="x", padx=24, pady=(0, 6))

        for name, icon, _ in NAV_ITEMS:
            button = ctk.CTkButton(
                sidebar,
                text=f"{icon}   {name}",
                height=44,
                corner_radius=8,
                fg_color="transparent",
                hover_color=theme.COLOR_SIDEBAR_HOVER,
                text_color=theme.COLOR_MUTED,
                font=theme.FONT_NAV,
                anchor="w",
                command=lambda chosen=name: self.show_page(chosen),
            )
            button.pack(fill="x", padx=14, pady=2)
            self._nav_buttons[name] = button

        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=20, pady=18)

        ctk.CTkLabel(
            footer,
            text="MANUAL STRUCTURES",
            font=theme.FONT_TINY,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        ).pack(fill="x", pady=(0, 4))

        for line in (
            "Array  ·  20 parking slots",
            "Queue  ·  FIFO waiting line",
            "Stack  ·  undo history",
            "Linked List  ·  log & history",
        ):
            ctk.CTkLabel(
                footer,
                text=line,
                font=theme.FONT_TINY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).pack(fill="x", pady=1)

    def _build_content(self) -> None:
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=theme.PAD_OUTER,
            pady=theme.PAD_OUTER,
        )
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        for name, _, page_class in NAV_ITEMS:
            page = page_class(self.content, self)
            page.grid(row=0, column=0, sticky="nsew")
            page.grid_remove()
            self._pages[name] = page

    def _build_statusbar(self) -> None:
        bar = ctk.CTkFrame(self, fg_color=theme.COLOR_SIDEBAR, corner_radius=0)
        bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        bar.grid_columnconfigure(1, weight=1)

        self._status_icon = ctk.CTkLabel(
            bar,
            text="•",
            width=22,
            font=theme.FONT_BODY,
            text_color=theme.COLOR_MUTED,
        )
        self._status_icon.grid(row=0, column=0, sticky="w", padx=(16, 0), pady=7)

        self._status_label = ctk.CTkLabel(
            bar,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self._status_label.grid(row=0, column=1, sticky="ew")

        ctk.CTkLabel(
            bar,
            text="FIFO queue   •   LIFO undo   •   no database",
            font=theme.FONT_TINY,
            text_color=theme.COLOR_MUTED,
        ).grid(row=0, column=2, sticky="e", padx=16)

    # ------------------------------------------------------------------
    # Navigation and refresh
    # ------------------------------------------------------------------

    def show_page(self, name: str) -> None:
        """Raise one page and highlight its sidebar button."""
        for page_name, page in self._pages.items():
            if page_name == name:
                page.grid()
            else:
                page.grid_remove()

        for button_name, button in self._nav_buttons.items():
            active = button_name == name
            button.configure(
                fg_color=theme.COLOR_ACCENT if active else "transparent",
                hover_color=(
                    theme.COLOR_ACCENT_HOVER
                    if active
                    else theme.COLOR_SIDEBAR_HOVER
                ),
                text_color="#ffffff" if active else theme.COLOR_MUTED,
            )

        page = self._pages[name]
        if hasattr(page, "refresh"):
            page.refresh()

    def refresh(self) -> None:
        """Re-read every snapshot and update all five pages."""
        for page in self._pages.values():
            page.refresh()

    def handle_result(self, result: OperationResult) -> None:
        """Show the message, then refresh every page after an operation."""
        self.set_status(result.message, result.ok)
        self.refresh()

    def set_status(self, message: str, ok: bool | None = None) -> None:
        """Show ``message`` in green (ok), red (error) or grey (info)."""
        if ok is True:
            color, icon = theme.COLOR_SUCCESS, "✓"
        elif ok is False:
            color, icon = theme.COLOR_ERROR, "⚠"
        else:
            color, icon = theme.COLOR_MUTED, "•"

        self._status_icon.configure(text=icon, text_color=color)
        self._status_label.configure(text=message, text_color=color)


def run_app() -> None:
    """Create the window and start the Tk event loop."""
    app = ParkingApp()
    app.mainloop()

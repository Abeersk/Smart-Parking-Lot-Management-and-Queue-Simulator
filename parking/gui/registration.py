"""Vehicle registration page: check in, search, check out and undo."""

import customtkinter as ctk

from parking import config
from parking.gui import theme
from parking.gui.panels import (
    PageHeader,
    SectionCard,
    field_label,
    make_entry,
)


class RegistrationPage(ctk.CTkFrame):
    """Forms for registering, searching, exiting and undoing a vehicle."""

    def __init__(self, master, app) -> None:
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.lot = app.lot
        self._build()

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)
        scroll.grid_columnconfigure(1, weight=1)

        PageHeader(
            scroll,
            "Vehicle Registration",
            "Register, search, check out or undo a vehicle. Every action updates all pages.",
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, theme.PAD_CARD),
        )

        self._build_checkin(scroll)
        self._build_search(scroll)
        self._build_checkout(scroll)

    def _build_checkin(self, master) -> None:
        card = SectionCard(
            master,
            "Register Vehicle",
            "Parks in the first free space, or joins the waiting queue when full.",
        )
        card.grid(
            row=1,
            column=0,
            sticky="new",
            padx=(0, theme.PAD_SMALL),
            pady=(0, theme.PAD_SMALL),
        )
        content = card.content
        content.grid_columnconfigure(0, weight=1)

        field_label(content, "Registration number").grid(row=0, column=0, sticky="w")
        self.plate_entry = make_entry(content, "e.g. ABC-123")
        self.plate_entry.grid(row=1, column=0, sticky="ew", pady=(4, 10))
        self.plate_entry.bind("<Return>", lambda event: self._park_vehicle())

        field_label(content, "Vehicle type").grid(row=2, column=0, sticky="w")
        self.type_menu = ctk.CTkOptionMenu(
            content,
            values=list(config.VEHICLE_TYPES),
            height=theme.CONTROL_HEIGHT,
            corner_radius=8,
            fg_color=theme.COLOR_CARD_ALT,
            button_color=theme.COLOR_ACCENT,
            button_hover_color=theme.COLOR_ACCENT_HOVER,
            text_color=theme.COLOR_TEXT,
            font=theme.FONT_BODY,
        )
        self.type_menu.set("Car")
        self.type_menu.grid(row=3, column=0, sticky="ew", pady=(4, 14))

        ctk.CTkButton(
            content,
            text="🚗  Park Vehicle",
            height=theme.CONTROL_HEIGHT + 2,
            corner_radius=8,
            fg_color=theme.COLOR_ACCENT,
            hover_color=theme.COLOR_ACCENT_HOVER,
            font=theme.FONT_BODY,
            command=self._park_vehicle,
        ).grid(row=4, column=0, sticky="ew")

        self.lot_summary = ctk.CTkLabel(
            content,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.lot_summary.grid(row=5, column=0, sticky="w", pady=(10, 0))

    def _build_search(self, master) -> None:
        card = SectionCard(
            master,
            "Find Vehicle",
            "Checks both the parked vehicles and the waiting queue.",
        )
        card.grid(
            row=1,
            column=1,
            sticky="new",
            padx=(theme.PAD_SMALL, 0),
            pady=(0, theme.PAD_SMALL),
        )
        content = card.content
        content.grid_columnconfigure(0, weight=1)

        field_label(content, "Registration number").grid(row=0, column=0, sticky="w")
        self.search_entry = make_entry(content, "e.g. XYZ-789")
        self.search_entry.grid(row=1, column=0, sticky="ew", pady=(4, 10))
        self.search_entry.bind("<Return>", lambda event: self._search())

        ctk.CTkButton(
            content,
            text="🔍  Search",
            height=theme.CONTROL_HEIGHT,
            corner_radius=8,
            fg_color=theme.COLOR_ACCENT,
            hover_color=theme.COLOR_ACCENT_HOVER,
            font=theme.FONT_BODY,
            command=self._search,
        ).grid(row=2, column=0, sticky="ew")

        self.search_result = ctk.CTkLabel(
            content,
            text="Search for a parked or waiting vehicle.",
            font=theme.FONT_BODY,
            text_color=theme.COLOR_MUTED,
            anchor="w",
            justify="left",
            wraplength=360,
        )
        self.search_result.grid(row=3, column=0, sticky="ew", pady=(12, 0))

    def _build_checkout(self, master) -> None:
        card = SectionCard(
            master,
            "Check Out / Undo",
            "Releases the space. The first waiting vehicle is promoted automatically.",
        )
        card.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
        )
        content = card.content
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        field_label(content, "Registration number").grid(
            row=0, column=0, sticky="w", padx=(0, theme.PAD_SMALL)
        )
        self.out_plate = make_entry(content, "e.g. ABC-123")
        self.out_plate.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, theme.PAD_SMALL),
            pady=(4, 10),
        )
        self.out_plate.bind("<Return>", lambda event: self._checkout())

        field_label(content, "Minutes parked (optional)").grid(
            row=0, column=1, sticky="w", padx=(theme.PAD_SMALL, 0)
        )
        self.minutes_entry = make_entry(content, "blank = use the clock")
        self.minutes_entry.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(theme.PAD_SMALL, 0),
            pady=(4, 10),
        )
        self.minutes_entry.bind("<Return>", lambda event: self._checkout())

        ctk.CTkButton(
            content,
            text="Check Out",
            height=theme.CONTROL_HEIGHT,
            corner_radius=8,
            fg_color=theme.COLOR_OCCUPIED,
            hover_color="#b94740",
            font=theme.FONT_BODY,
            command=self._checkout,
        ).grid(row=2, column=0, sticky="ew", padx=(0, theme.PAD_SMALL))

        ctk.CTkButton(
            content,
            text="↩  Undo Last Registration",
            height=theme.CONTROL_HEIGHT,
            corner_radius=8,
            fg_color=theme.COLOR_CARD_ALT,
            hover_color=theme.COLOR_SIDEBAR_HOVER,
            border_width=1,
            border_color=theme.COLOR_BORDER,
            font=theme.FONT_BODY,
            command=self._undo,
        ).grid(row=2, column=1, sticky="ew", padx=(theme.PAD_SMALL, 0))

        ctk.CTkLabel(
            content,
            text=(
                "Manual minutes are only for demos. Undo never reverses a "
                "completed exit."
            ),
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _park_vehicle(self) -> None:
        result = self.lot.check_in(self.plate_entry.get(), self.type_menu.get())
        self.app.handle_result(result)
        if result.ok:
            self.plate_entry.delete(0, "end")

    def _search(self) -> None:
        plate = self.search_entry.get().strip()
        if not plate:
            self.app.set_status("Enter a registration number to search.", False)
            return

        result = self.lot.search(plate)
        self.search_result.configure(
            text=result.message,
            text_color=theme.COLOR_SUCCESS if result.ok else theme.COLOR_ERROR,
        )
        self.app.set_status(result.message, result.ok)

    def _checkout(self) -> None:
        plate = self.out_plate.get().strip()
        if not plate:
            self.app.set_status("Enter a registration number to check out.", False)
            return

        raw_minutes = self.minutes_entry.get().strip()
        minutes = None
        if raw_minutes:
            try:
                minutes = int(raw_minutes)
            except ValueError:
                self.app.set_status(
                    "Minutes must be a whole number, or leave the field blank.",
                    False,
                )
                return

        result = self.lot.check_out(plate, minutes)
        self.app.handle_result(result)
        if result.ok:
            self.out_plate.delete(0, "end")
            self.minutes_entry.delete(0, "end")

    def _undo(self) -> None:
        result = self.lot.undo_last_check_in()
        self.app.handle_result(result)

    def refresh(self) -> None:
        """Show the current occupancy next to the registration form."""
        stats = self.lot.stats()
        self.lot_summary.configure(
            text=(
                f"Occupied {stats['occupied']}/{stats['capacity']}   •   "
                f"Waiting {stats['waiting']}   •   "
                f"Available {stats['free']}"
            )
        )

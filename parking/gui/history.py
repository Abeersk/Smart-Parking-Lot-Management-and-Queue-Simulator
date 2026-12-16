"""Parking history page: completed sessions with search and delete."""

import customtkinter as ctk

from parking.gui import theme
from parking.gui.panels import (
    PageHeader,
    SectionCard,
    clear_children,
    empty_state,
    make_entry,
)
from parking.services.billing import format_money


class HistoryPage(ctk.CTkFrame):
    """Table of completed sessions stored in the LinkedList."""

    def __init__(self, master, app) -> None:
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.lot = app.lot
        self._filter = None
        self._build()
        self.refresh()

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        PageHeader(
            self,
            "Parking History",
            "Every completed session is stored with entry time, exit time and fee.",
        ).grid(row=0, column=0, sticky="ew")

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", pady=(theme.PAD_SMALL, 10))
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = make_entry(toolbar, "Search by registration number")
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.search_entry.bind("<Return>", lambda event: self._search())

        ctk.CTkButton(
            toolbar,
            text="🔍  Search",
            width=110,
            height=theme.CONTROL_HEIGHT,
            corner_radius=8,
            fg_color=theme.COLOR_ACCENT,
            hover_color=theme.COLOR_ACCENT_HOVER,
            font=theme.FONT_BODY,
            command=self._search,
        ).grid(row=0, column=1, padx=(0, 8))

        ctk.CTkButton(
            toolbar,
            text="Show all",
            width=100,
            height=theme.CONTROL_HEIGHT,
            corner_radius=8,
            fg_color=theme.COLOR_CARD_ALT,
            hover_color=theme.COLOR_SIDEBAR_HOVER,
            border_width=1,
            border_color=theme.COLOR_BORDER,
            font=theme.FONT_BODY,
            command=self._show_all,
        ).grid(row=0, column=2)

        card = SectionCard(self, title="Completed Sessions")
        card.grid(row=2, column=0, sticky="nsew")

        self.info = ctk.CTkLabel(
            card.content,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.info.pack(fill="x", pady=(0, 4))

        header = ctk.CTkFrame(card.content, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 4))
        self._configure_columns(header)
        for column, text in enumerate(
            ("Registration", "Type", "Slot", "Entry", "Exit", "Fee", "")
        ):
            ctk.CTkLabel(
                header,
                text=text,
                font=theme.FONT_SMALL,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).grid(row=0, column=column, sticky="ew", padx=6)

        self.rows = ctk.CTkScrollableFrame(card.content, fg_color="transparent")
        self.rows.pack(fill="both", expand=True)

    @staticmethod
    def _configure_columns(frame) -> None:
        """Use the same column sizes for the header and every row."""
        frame.grid_columnconfigure(0, weight=2, minsize=140)
        frame.grid_columnconfigure(1, weight=1, minsize=80)
        frame.grid_columnconfigure(2, weight=0, minsize=55)
        frame.grid_columnconfigure(3, weight=1, minsize=110)
        frame.grid_columnconfigure(4, weight=1, minsize=110)
        frame.grid_columnconfigure(5, weight=0, minsize=90)
        frame.grid_columnconfigure(6, weight=0, minsize=80)

    def refresh(self) -> None:
        """Rebuild the table, keeping the current search filter."""
        if self._filter:
            sessions = self.lot.find_history(self._filter)
        else:
            sessions = self.lot.history_records()

        total = sum(session.fee for session in sessions)
        self.info.configure(
            text=(
                f"{len(sessions)} session(s)   •   "
                f"total {format_money(total)}"
                + (f"   •   filter: {self._filter}" if self._filter else "")
            )
        )

        clear_children(self.rows)
        if not sessions:
            message = (
                f"No sessions found for {self._filter}."
                if self._filter
                else "No completed sessions yet.\nCheck out a vehicle to create one."
            )
            empty_state(self.rows, message).pack(pady=44)
            return

        for index, session in enumerate(sessions):
            background = (
                theme.COLOR_CARD_ALT if index % 2 == 0 else theme.COLOR_CARD
            )
            row = ctk.CTkFrame(
                self.rows, fg_color=background, corner_radius=8
            )
            row.pack(fill="x", padx=2, pady=3)
            self._configure_columns(row)

            values = (
                session.plate,
                session.vehicle_type,
                f"#{session.slot_number}",
                theme.format_stamp(session.entry_time),
                theme.format_stamp(session.exit_time),
                format_money(session.fee),
            )
            for column, value in enumerate(values):
                color = theme.COLOR_TEXT if column == 0 else theme.COLOR_MUTED
                font = theme.FONT_BODY if column == 0 else theme.FONT_SMALL
                ctk.CTkLabel(
                    row,
                    text=value,
                    font=font,
                    text_color=color,
                    anchor="w",
                ).grid(row=0, column=column, sticky="w", padx=6, pady=9)

            ctk.CTkButton(
                row,
                text="Delete",
                width=70,
                height=28,
                corner_radius=6,
                fg_color=theme.COLOR_ERROR,
                hover_color="#c0453f",
                font=theme.FONT_SMALL,
                command=lambda chosen=session: self._delete(chosen),
            ).grid(row=0, column=6, sticky="e", padx=6)

    def _search(self) -> None:
        plate = self.search_entry.get().strip().upper()
        self._filter = plate or None
        self.refresh()
        if self._filter:
            self.app.set_status(f"Showing history for {self._filter}.", None)
        else:
            self.app.set_status("Showing all completed sessions.", None)

    def _show_all(self) -> None:
        self.search_entry.delete(0, "end")
        self._filter = None
        self.refresh()
        self.app.set_status("Showing all completed sessions.", None)

    def _delete(self, session) -> None:
        result = self.lot.delete_history_record(session)
        self.app.handle_result(result)

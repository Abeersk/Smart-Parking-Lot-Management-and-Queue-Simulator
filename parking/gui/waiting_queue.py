"""Waiting queue page: FIFO order of vehicles waiting for a space."""

import customtkinter as ctk

from parking import config
from parking.gui import theme
from parking.gui.panels import (
    PageHeader,
    SectionCard,
    clear_children,
    empty_state,
)


class WaitingQueuePage(ctk.CTkFrame):
    """Shows the queue from front to back, in FIFO order."""

    def __init__(self, master, app) -> None:
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.lot = app.lot
        self._build()
        self.refresh()

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        PageHeader(
            self,
            "Waiting Queue",
            "Vehicles are served in FIFO order: the top vehicle parks first when a space frees.",
        ).grid(row=0, column=0, sticky="ew")

        self.info = ctk.CTkLabel(
            self,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.info.grid(row=1, column=0, sticky="ew", pady=(4, theme.PAD_CARD))

        card = SectionCard(
            self,
            title="Queue contents",
            subtitle="First in, first out — no reordering.",
        )
        card.grid(row=2, column=0, sticky="nsew")

        header = ctk.CTkFrame(card.content, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 4))
        self._configure_columns(header)
        for column, text in enumerate(
            ("Position", "Registration", "Type", "Entry time")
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
        frame.grid_columnconfigure(0, weight=0, minsize=95)
        frame.grid_columnconfigure(1, weight=2, minsize=140)
        frame.grid_columnconfigure(2, weight=1, minsize=100)
        frame.grid_columnconfigure(3, weight=1, minsize=100)

    def refresh(self) -> None:
        """Rebuild the queue table from the service snapshot."""
        waiting = self.lot.waiting_snapshot()
        self.info.configure(
            text=(
                f"{len(waiting)} vehicle(s) waiting   •   "
                f"capacity {config.MAX_WAITING}"
            )
        )

        clear_children(self.rows)
        if not waiting:
            empty_state(
                self.rows,
                "No vehicles are waiting.\nNew arrivals take a free space immediately.",
            ).pack(pady=44)
            return

        for index, item in enumerate(waiting):
            background = (
                theme.COLOR_CARD_ALT if index % 2 == 0 else theme.COLOR_CARD
            )
            row = ctk.CTkFrame(
                self.rows, fg_color=background, corner_radius=8
            )
            row.pack(fill="x", padx=2, pady=3)
            self._configure_columns(row)

            if index == 0:
                position = "1 • next"
                position_color = theme.COLOR_WAITING
            else:
                position = str(item["position"])
                position_color = theme.COLOR_TEXT

            ctk.CTkLabel(
                row,
                text=position,
                font=theme.FONT_SMALL,
                text_color=position_color,
                anchor="w",
            ).grid(row=0, column=0, sticky="w", padx=8, pady=10)

            ctk.CTkLabel(
                row,
                text=item["plate"],
                font=theme.FONT_BODY,
                text_color=theme.COLOR_TEXT,
                anchor="w",
            ).grid(row=0, column=1, sticky="w", padx=6)

            ctk.CTkLabel(
                row,
                text=item["vehicle_type"],
                font=theme.FONT_BODY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).grid(row=0, column=2, sticky="w", padx=6)

            ctk.CTkLabel(
                row,
                text=theme.format_clock(item["entry_time"]),
                font=theme.FONT_BODY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).grid(row=0, column=3, sticky="w", padx=6)

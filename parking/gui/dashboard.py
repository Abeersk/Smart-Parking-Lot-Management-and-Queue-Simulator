"""Dashboard page: live counters and the colour-coded parking grid."""

import customtkinter as ctk

from parking import config
from parking.gui import theme
from parking.gui.panels import PageHeader, SectionCard, StatCard
from parking.services.billing import format_money


class DashboardPage(ctk.CTkFrame):
    """Overview of the lot: counters, slots and session totals."""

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
            "Dashboard",
            "Live overview of the parking lot and the waiting queue.",
        ).grid(row=0, column=0, sticky="ew", pady=(0, theme.PAD_CARD))

        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.grid(row=1, column=0, sticky="ew", pady=(0, theme.PAD_CARD))
        for column in range(4):
            stats.grid_columnconfigure(column, weight=1, uniform="stat")

        self.stat_cards = {
            "total": StatCard(stats, "Total spaces", "▦", theme.COLOR_TEXT),
            "occupied": StatCard(stats, "Occupied", "🚗", theme.COLOR_OCCUPIED),
            "available": StatCard(stats, "Available", "✅", theme.COLOR_FREE),
            "waiting": StatCard(stats, "Waiting", "⏳", theme.COLOR_WAITING),
        }
        for column, card in enumerate(self.stat_cards.values()):
            card.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=(0 if column == 0 else 10, 0),
            )

        grid_card = SectionCard(self, title="Parking Grid")
        grid_card.grid(row=2, column=0, sticky="nsew")

        legend = ctk.CTkFrame(grid_card.content, fg_color="transparent")
        legend.pack(fill="x", pady=(0, theme.PAD_SMALL))
        ctk.CTkLabel(
            legend,
            text="● Free",
            text_color=theme.COLOR_FREE,
            font=theme.FONT_SMALL,
        ).pack(side="left")
        ctk.CTkLabel(
            legend,
            text="● Occupied",
            text_color=theme.COLOR_OCCUPIED,
            font=theme.FONT_SMALL,
        ).pack(side="left", padx=(14, 0))
        ctk.CTkLabel(
            legend,
            text=f"{config.GRID_ROWS} × {config.GRID_COLS} spaces",
            text_color=theme.COLOR_MUTED,
            font=theme.FONT_SMALL,
        ).pack(side="right")

        self.grid_frame = ctk.CTkFrame(grid_card.content, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True)

        for column in range(config.GRID_COLS):
            self.grid_frame.grid_columnconfigure(column, weight=1, uniform="slot")
        for row in range(config.GRID_ROWS):
            self.grid_frame.grid_rowconfigure(row, weight=1, uniform="slotrow")

        self.slot_widgets = []
        for index in range(config.LOT_CAPACITY):
            row, column = divmod(index, config.GRID_COLS)
            card = ctk.CTkFrame(
                self.grid_frame,
                fg_color=theme.COLOR_FREE_BG,
                corner_radius=8,
                border_width=1,
                border_color=theme.COLOR_FREE,
            )
            card.grid(row=row, column=column, sticky="nsew", padx=5, pady=5)

            ctk.CTkLabel(
                card,
                text=f"{index + 1:02d}",
                font=theme.FONT_TINY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).pack(fill="x", padx=10, pady=(6, 0))

            plate = ctk.CTkLabel(
                card,
                text="FREE",
                font=theme.FONT_SLOT,
                text_color=theme.COLOR_FREE,
                anchor="w",
            )
            plate.pack(fill="x", padx=10)

            detail = ctk.CTkLabel(
                card,
                text="Available",
                font=theme.FONT_TINY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            )
            detail.pack(fill="x", padx=10, pady=(0, 6))

            self.slot_widgets.append((card, plate, detail))

        self.summary = ctk.CTkLabel(
            self,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.summary.grid(row=3, column=0, sticky="ew", pady=(theme.PAD_SMALL, 0))

    def refresh(self) -> None:
        """Re-read stats and slots from the parking lot."""
        stats = self.lot.stats()
        self.stat_cards["total"].set_value(stats["capacity"])
        self.stat_cards["occupied"].set_value(stats["occupied"])
        self.stat_cards["available"].set_value(stats["free"])
        self.stat_cards["waiting"].set_value(stats["waiting"])

        for snapshot, (card, plate, detail) in zip(
            self.lot.slots_snapshot(), self.slot_widgets
        ):
            if snapshot["is_free"]:
                card.configure(
                    fg_color=theme.COLOR_FREE_BG,
                    border_color=theme.COLOR_FREE,
                )
                plate.configure(text="FREE", text_color=theme.COLOR_FREE)
                detail.configure(text="Available")
            else:
                card.configure(
                    fg_color=theme.COLOR_OCCUPIED_BG,
                    border_color=theme.COLOR_OCCUPIED,
                )
                plate.configure(text=snapshot["plate"], text_color=theme.COLOR_TEXT)
                detail.configure(
                    text=(
                        f"{snapshot['vehicle_type']} • "
                        f"{theme.format_clock(snapshot['entry_time'])}"
                    )
                )

        self.summary.configure(
            text=(
                f"Revenue {format_money(stats['revenue'])}   •   "
                f"Check-ins {stats['check_ins']}   •   "
                f"Check-outs {stats['check_outs']}   •   "
                f"History {stats['history']}"
            )
        )

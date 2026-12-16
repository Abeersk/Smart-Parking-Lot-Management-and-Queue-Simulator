"""Data Structures Visualizer page.

Shows what the four manual structures currently hold:

    Array      -> the parking slots (fixed capacity)
    Queue      -> the FIFO waiting line
    LinkedList -> the completed parking sessions
    Stack      -> the undo history

Every card also shows the structure's size and a few counters, so a demo can
point at the data structure behind each screen.
"""

import customtkinter as ctk

from parking import config
from parking.gui import theme
from parking.gui.panels import (
    PageHeader,
    SectionCard,
    clear_children,
    empty_state,
)
from parking.services.billing import format_money

STATE_STYLES = {
    "parked": ("parked", theme.COLOR_FREE),
    "waiting": ("queued", theme.COLOR_WAITING),
    "left": ("already left", theme.COLOR_ERROR),
}


class VisualizerPage(ctk.CTkFrame):
    """Live view of the Array, Queue, LinkedList and Stack."""

    def __init__(self, master, app) -> None:
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.lot = app.lot
        self._build()
        self.refresh()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        PageHeader(
            self,
            "Data Structures Visualizer",
            "The four hand-written data structures and what they hold right now.",
        ).grid(row=0, column=0, sticky="ew", pady=(0, theme.PAD_CARD))

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1, uniform="vis")
        self.scroll.grid_columnconfigure(1, weight=1, uniform="vis")

        self._build_array()
        self._build_queue()
        self._build_linked_list()
        self._build_stack()
        self._build_activity()

    def _build_array(self) -> None:
        card = SectionCard(
            self.scroll,
            title="Array — parking slots",
            subtitle="Fixed capacity: index 0 is slot 1, index 19 is slot 20.",
        )
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=(0, 8))

        self.array_info = ctk.CTkLabel(
            card.content,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.array_info.pack(fill="x")

        grid = ctk.CTkFrame(card.content, fg_color="transparent")
        grid.pack(fill="x", pady=(6, 0))
        for column in range(config.GRID_COLS):
            grid.grid_columnconfigure(column, weight=1, uniform="cell")

        self.array_cells = []
        for index in range(config.LOT_CAPACITY):
            row, column = divmod(index, config.GRID_COLS)
            cell = ctk.CTkFrame(
                grid,
                fg_color=theme.COLOR_CARD_ALT,
                corner_radius=6,
                border_width=1,
                border_color=theme.COLOR_BORDER,
            )
            cell.grid(row=row, column=column, sticky="nsew", padx=3, pady=3)

            ctk.CTkLabel(
                cell,
                text=f"[{index}] slot {index + 1}",
                font=theme.FONT_TINY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).pack(fill="x", padx=8, pady=(5, 0))

            value = ctk.CTkLabel(
                cell,
                text="None",
                font=theme.FONT_SMALL,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            )
            value.pack(fill="x", padx=8, pady=(0, 5))
            self.array_cells.append((cell, value))

    def _build_queue(self) -> None:
        card = SectionCard(
            self.scroll,
            title="Queue — waiting line",
            subtitle="Circular buffer: first in, first out. Front leaves first.",
        )
        card.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=(0, 8))

        self.queue_info = ctk.CTkLabel(
            card.content,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.queue_info.pack(fill="x")

        self.queue_box = ctk.CTkFrame(
            card.content,
            fg_color=theme.COLOR_CARD_ALT,
            corner_radius=8,
        )
        self.queue_box.pack(fill="x", pady=(6, 0))
        for column in range(5):
            self.queue_box.grid_columnconfigure(column, weight=1, uniform="queue")

    def _build_linked_list(self) -> None:
        card = SectionCard(
            self.scroll,
            title="Linked List — parking history",
            subtitle="Each node holds one completed session; head is newest.",
        )
        card.grid(row=1, column=0, sticky="nsew", padx=(0, 6), pady=(0, 8))

        self.list_info = ctk.CTkLabel(
            card.content,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.list_info.pack(fill="x")

        self.list_box = ctk.CTkFrame(
            card.content,
            fg_color=theme.COLOR_CARD_ALT,
            corner_radius=8,
        )
        self.list_box.pack(fill="x", pady=(6, 0))

    def _build_stack(self) -> None:
        card = SectionCard(
            self.scroll,
            title="Stack — undo history",
            subtitle="Last in, first out: the top entry is undone next.",
        )
        card.grid(row=1, column=1, sticky="nsew", padx=(6, 0), pady=(0, 8))

        self.stack_info = ctk.CTkLabel(
            card.content,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        )
        self.stack_info.pack(fill="x")

        self.stack_box = ctk.CTkFrame(
            card.content,
            fg_color=theme.COLOR_CARD_ALT,
            corner_radius=8,
        )
        self.stack_box.pack(fill="x", pady=(6, 0))

    def _build_activity(self) -> None:
        card = SectionCard(
            self.scroll,
            title="Recent operations",
            subtitle="Newest activity log entry first — stored in a LinkedList.",
        )
        card.grid(row=2, column=0, columnspan=2, sticky="ew")

        self.activity_box = ctk.CTkFrame(card.content, fg_color="transparent")
        self.activity_box.pack(fill="x")

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------

    def refresh(self) -> None:
        """Rebuild every visualizer card from the service snapshots."""
        self._refresh_array()
        self._refresh_queue()
        self._refresh_linked_list()
        self._refresh_stack()
        self._refresh_activity()

    def _refresh_array(self) -> None:
        slots = self.lot.slots_snapshot()
        filled = sum(1 for slot in slots if not slot["is_free"])
        first_empty = next(
            (slot["number"] - 1 for slot in slots if slot["is_free"]), None
        )
        first_text = "none (full)" if first_empty is None else str(first_empty)
        self.array_info.configure(
            text=(
                f"filled {filled} / {len(slots)}   •   "
                f"first empty index: {first_text}"
            )
        )

        for slot, (cell, value) in zip(slots, self.array_cells):
            if slot["is_free"]:
                cell.configure(
                    fg_color=theme.COLOR_CARD_ALT,
                    border_color=theme.COLOR_BORDER,
                )
                value.configure(text="None", text_color=theme.COLOR_MUTED)
            else:
                cell.configure(
                    fg_color=theme.COLOR_OCCUPIED_BG,
                    border_color=theme.COLOR_OCCUPIED,
                )
                value.configure(text=slot["plate"], text_color=theme.COLOR_TEXT)

    def _refresh_queue(self) -> None:
        waiting = self.lot.waiting_snapshot()
        self.queue_info.configure(
            text=(
                f"size {len(waiting)} / {config.MAX_WAITING}   •   "
                "front → back"
            )
        )

        clear_children(self.queue_box)
        if not waiting:
            empty_state(self.queue_box, "Queue is empty.").grid(
                row=0, column=0, columnspan=5, padx=16, pady=22, sticky="ew"
            )
            return

        for index, item in enumerate(waiting):
            row, column = divmod(index, 5)
            cell = ctk.CTkFrame(
                self.queue_box,
                fg_color=theme.COLOR_WAITING_BG,
                corner_radius=6,
                border_width=1,
                border_color=theme.COLOR_WAITING,
            )
            cell.grid(row=row, column=column, sticky="nsew", padx=5, pady=5)

            ctk.CTkLabel(
                cell,
                text=f"position {item['position']}",
                font=theme.FONT_TINY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).pack(fill="x", padx=9, pady=(5, 0))
            ctk.CTkLabel(
                cell,
                text=item["plate"],
                font=theme.FONT_SLOT,
                text_color=theme.COLOR_TEXT,
                anchor="w",
            ).pack(fill="x", padx=9)
            ctk.CTkLabel(
                cell,
                text=item["vehicle_type"],
                font=theme.FONT_TINY,
                text_color=theme.COLOR_WAITING,
                anchor="w",
            ).pack(fill="x", padx=9, pady=(0, 5))

    def _refresh_linked_list(self) -> None:
        records = self.lot.history_records()
        self.list_info.configure(
            text=(
                f"size {len(records)}   •   head = newest   •   tail = oldest"
            )
        )

        clear_children(self.list_box)
        if not records:
            empty_state(self.list_box, "No completed sessions yet.").pack(
                pady=24
            )
            return

        visible = records[:4]
        for index, session in enumerate(visible):
            if index > 0:
                ctk.CTkLabel(
                    self.list_box,
                    text="→",
                    font=theme.FONT_BODY,
                    text_color=theme.COLOR_MUTED,
                ).pack(side="left", padx=1)

            node = ctk.CTkFrame(
                self.list_box,
                fg_color=theme.COLOR_CARD,
                corner_radius=6,
                border_width=1,
                border_color=theme.COLOR_ACCENT,
            )
            node.pack(side="left", padx=2, pady=8)

            ctk.CTkLabel(
                node,
                text="HEAD" if index == 0 else f"node {index + 1}",
                font=theme.FONT_TINY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).pack(fill="x", padx=10, pady=(5, 0))
            ctk.CTkLabel(
                node,
                text=session.plate,
                font=theme.FONT_SLOT,
                text_color=theme.COLOR_TEXT,
                anchor="w",
            ).pack(fill="x", padx=10)
            ctk.CTkLabel(
                node,
                text=f"slot #{session.slot_number}  •  {format_money(session.fee)}",
                font=theme.FONT_TINY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
            ).pack(fill="x", padx=10, pady=(0, 5))

        if len(records) > len(visible):
            ctk.CTkLabel(
                self.list_box,
                text=f"→  … {len(records) - len(visible)} more",
                font=theme.FONT_SMALL,
                text_color=theme.COLOR_MUTED,
            ).pack(side="left", padx=6)
        else:
            ctk.CTkLabel(
                self.list_box,
                text="→  NULL",
                font=theme.FONT_SMALL,
                text_color=theme.COLOR_MUTED,
            ).pack(side="left", padx=6)

    def _refresh_stack(self) -> None:
        undo = self.lot.undo_snapshot(limit=8)
        self.stack_info.configure(
            text=(
                f"size {undo['size']} / {undo['capacity']}   •   "
                "top = next to undo"
            )
        )

        clear_children(self.stack_box)
        if not undo["entries"]:
            empty_state(self.stack_box, "Undo stack is empty.").pack(
                padx=16, pady=24
            )
            return

        for index, entry in enumerate(undo["entries"]):
            state_text, state_color = STATE_STYLES[entry["state"]]
            row = ctk.CTkFrame(
                self.stack_box,
                fg_color=theme.COLOR_CARD if index % 2 == 0 else theme.COLOR_CARD_ALT,
                corner_radius=6,
            )
            row.pack(fill="x", padx=8, pady=3)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row,
                text="TOP" if index == 0 else f"#{index + 1}",
                width=48,
                font=theme.FONT_TINY,
                text_color=theme.COLOR_ACCENT if index == 0 else theme.COLOR_MUTED,
                anchor="w",
            ).grid(row=0, column=0, sticky="w", padx=(8, 4), pady=7)

            ctk.CTkLabel(
                row,
                text=f"{entry['plate']}  ({entry['vehicle_type']})",
                font=theme.FONT_SMALL,
                text_color=theme.COLOR_TEXT,
                anchor="w",
            ).grid(row=0, column=1, sticky="w")

            ctk.CTkLabel(
                row,
                text=state_text,
                font=theme.FONT_TINY,
                text_color=state_color,
                anchor="e",
            ).grid(row=0, column=2, sticky="e", padx=8)

    def _refresh_activity(self) -> None:
        entries = self.lot.activity_snapshot(limit=8)

        clear_children(self.activity_box)
        if not entries:
            empty_state(self.activity_box, "No operations yet.").pack(pady=16)
            return

        for entry in entries:
            ctk.CTkLabel(
                self.activity_box,
                text=entry,
                font=theme.FONT_MONO,
                text_color=theme.COLOR_MUTED,
                anchor="w",
                justify="left",
                wraplength=980,
            ).pack(fill="x", pady=1)

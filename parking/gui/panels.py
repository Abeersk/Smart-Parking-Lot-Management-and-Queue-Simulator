"""Reusable frames and widgets shared by the five pages.

These widgets only *display* data passed in by a page and report user input
through callbacks. They never import ``ParkingLot`` or a data structure.
"""

import customtkinter as ctk

from parking.gui import theme


class PageHeader(ctk.CTkFrame):
    """Page title with a short explanation underneath."""

    def __init__(self, master, title: str, subtitle: str = "") -> None:
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(
            self,
            text=title,
            font=theme.FONT_TITLE,
            text_color=theme.COLOR_TEXT,
            anchor="w",
        ).pack(fill="x")
        if subtitle:
            ctk.CTkLabel(
                self,
                text=subtitle,
                font=theme.FONT_BODY,
                text_color=theme.COLOR_MUTED,
                anchor="w",
                justify="left",
            ).pack(fill="x", pady=(2, 0))


class SectionCard(ctk.CTkFrame):
    """A rounded card with an optional title and a content frame."""

    def __init__(self, master, title: str = "", subtitle: str = "", **kwargs) -> None:
        super().__init__(
            master,
            fg_color=theme.COLOR_CARD,
            corner_radius=theme.CARD_RADIUS,
            **kwargs,
        )
        self.grid_columnconfigure(0, weight=1)

        row = 0
        if title:
            ctk.CTkLabel(
                self,
                text=title,
                font=theme.FONT_SUBTITLE,
                text_color=theme.COLOR_TEXT,
                anchor="w",
            ).grid(
                row=row,
                column=0,
                sticky="ew",
                padx=theme.PAD_CARD,
                pady=(theme.PAD_CARD, 0),
            )
            row += 1

        if subtitle:
            ctk.CTkLabel(
                self,
                text=subtitle,
                font=theme.FONT_SMALL,
                text_color=theme.COLOR_MUTED,
                anchor="w",
                justify="left",
            ).grid(
                row=row,
                column=0,
                sticky="ew",
                padx=theme.PAD_CARD,
                pady=(2, 0),
            )
            row += 1

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(
            row=row,
            column=0,
            sticky="nsew",
            padx=theme.PAD_CARD,
            pady=(theme.PAD_SMALL, theme.PAD_CARD),
        )
        self.grid_rowconfigure(row, weight=1)


class StatCard(ctk.CTkFrame):
    """One dashboard counter (title + large value)."""

    def __init__(self, master, title: str, icon: str, color: str) -> None:
        super().__init__(
            master, fg_color=theme.COLOR_CARD, corner_radius=theme.CARD_RADIUS
        )
        ctk.CTkLabel(
            self,
            text=f"{icon}  {title}",
            font=theme.FONT_SMALL,
            text_color=theme.COLOR_MUTED,
            anchor="w",
        ).pack(fill="x", padx=theme.PAD_CARD, pady=(12, 0))

        self._value = ctk.CTkLabel(
            self,
            text="0",
            font=theme.FONT_STAT,
            text_color=color,
            anchor="w",
        )
        self._value.pack(fill="x", padx=theme.PAD_CARD - 2, pady=(0, 10))

    def set_value(self, value) -> None:
        """Update the displayed number."""
        self._value.configure(text=str(value))


def field_label(master, text: str) -> ctk.CTkLabel:
    """Create a muted label used above inputs."""
    return ctk.CTkLabel(
        master,
        text=text,
        font=theme.FONT_SMALL,
        text_color=theme.COLOR_MUTED,
        anchor="w",
    )


def make_entry(master, placeholder: str = "") -> ctk.CTkEntry:
    """Create a styled single-line input."""
    return ctk.CTkEntry(
        master,
        height=theme.CONTROL_HEIGHT,
        corner_radius=8,
        fg_color=theme.COLOR_CARD_ALT,
        border_color=theme.COLOR_BORDER,
        text_color=theme.COLOR_TEXT,
        placeholder_text=placeholder,
        font=theme.FONT_BODY,
    )


def empty_state(master, text: str) -> ctk.CTkLabel:
    """Create the centered "nothing here yet" message."""
    return ctk.CTkLabel(
        master,
        text=text,
        font=theme.FONT_BODY,
        text_color=theme.COLOR_MUTED,
        anchor="center",
        justify="center",
    )


def clear_children(widget) -> None:
    """Destroy every child widget (used to rebuild tables)."""
    for child in widget.winfo_children():
        child.destroy()

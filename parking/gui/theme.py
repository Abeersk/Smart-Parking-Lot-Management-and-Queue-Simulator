"""GUI theme: colors, fonts, spacing and small formatting helpers.

Keep every color and font here so the five pages stay consistent.
"""

# --- Colors (dark theme) -------------------------------------------------
COLOR_BG = "#0d1520"            # window background
COLOR_SIDEBAR = "#111c29"       # navigation panel
COLOR_SIDEBAR_HOVER = "#1b2a3a"
COLOR_CARD = "#18232f"          # cards / panels
COLOR_CARD_ALT = "#1e2c3a"      # inputs, zebra rows
COLOR_BORDER = "#2b3a49"

COLOR_TEXT = "#f2f6fa"
COLOR_MUTED = "#93a4b5"
COLOR_ACCENT = "#3b82f6"        # primary buttons / active nav
COLOR_ACCENT_HOVER = "#2f6fd0"

COLOR_FREE = "#2e9e63"          # free slot
COLOR_FREE_BG = "#13301f"
COLOR_OCCUPIED = "#d0554e"      # occupied slot
COLOR_OCCUPIED_BG = "#351b1a"
COLOR_WAITING = "#d99a2b"       # waiting queue
COLOR_WAITING_BG = "#33280f"
COLOR_SUCCESS = "#4cc38a"       # status messages
COLOR_ERROR = "#e5534b"

# --- Fonts ---------------------------------------------------------------
FONT_FAMILY = "Segoe UI"
FONT_LOGO = (FONT_FAMILY, 20, "bold")
FONT_TITLE = (FONT_FAMILY, 24, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 15, "bold")
FONT_NAV = (FONT_FAMILY, 14)
FONT_BODY = (FONT_FAMILY, 13)
FONT_SMALL = (FONT_FAMILY, 12)
FONT_TINY = (FONT_FAMILY, 11)
FONT_STAT = (FONT_FAMILY, 30, "bold")
FONT_SLOT = (FONT_FAMILY, 13, "bold")
FONT_MONO = ("Consolas", 12)

# --- Spacing / sizes -----------------------------------------------------
PAD_OUTER = 22
PAD_CARD = 16
PAD_SMALL = 8
CARD_RADIUS = 12
CONTROL_HEIGHT = 38


def format_clock(value) -> str:
    """Return ``HH:MM`` for a datetime, or a dash when empty. O(1)."""
    return value.strftime("%H:%M") if value else "—"


def format_stamp(value) -> str:
    """Return ``DD Mon HH:MM`` for a datetime, or a dash. O(1)."""
    return value.strftime("%d %b %H:%M") if value else "—"

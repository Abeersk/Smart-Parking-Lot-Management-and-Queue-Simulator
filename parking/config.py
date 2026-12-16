"""Project-wide constants.

Change a value here instead of hard-coding numbers in the logic or the GUI.
"""

# --- Parking lot ---------------------------------------------------------
LOT_CAPACITY = 20          # fixed number of slots
GRID_ROWS = 4              # slot grid layout used by the GUI
GRID_COLS = 5
MAX_WAITING = 20           # maximum vehicles allowed in the waiting queue
UNDO_CAPACITY = 50         # maximum check-ins remembered by the undo stack

# --- Vehicles and billing ------------------------------------------------
VEHICLE_TYPES = ("Bike", "Car", "Truck")

RATES_PER_HOUR = {
    "Bike": 20,
    "Car": 50,
    "Truck": 80,
}

MIN_BILLED_MINUTES = 60    # every stay costs at least one hour
CURRENCY = "Rs."

# --- Application ---------------------------------------------------------
APP_TITLE = "Smart Parking Lot Management and Queue Simulator"
WINDOW_SIZE = "1180x760"
MIN_WINDOW_SIZE = (980, 640)

"""Smart Parking Lot Management and Queue Simulator.

Package layout:
    parking.config            constants (capacity, rates, ...)
    parking.models            plain data models
    parking.data_structures   Array, Queue, LinkedList, Stack (manual)
    parking.services          billing, activity log, parking lot logic
    parking.gui               CustomTkinter window, theme and panels

The GUI package is only imported when the application starts, so the data
structures and services can be tested without CustomTkinter.
"""

__version__ = "0.1.0"

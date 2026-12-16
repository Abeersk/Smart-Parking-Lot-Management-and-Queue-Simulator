"""Entry point for the Smart Parking Lot simulator.

Launches the CustomTkinter desktop application. Run the tests with
``python -m unittest discover -v`` and start the app with ``python main.py``.
"""

from parking import config


def main() -> None:
    """Open the parking simulator window."""
    try:
        from parking.gui.app import run_app
    except ImportError:
        print("CustomTkinter is not installed.")
        print("Install the requirements with:")
        print("    python -m pip install -r requirements.txt")
        return

    print(f"Starting {config.APP_TITLE}...")
    run_app()


if __name__ == "__main__":
    main()

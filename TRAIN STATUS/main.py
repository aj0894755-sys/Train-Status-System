# main.py

import sys
from typing import Any

from logging_config import configure_logging
from database import build_database
from menu import main_menu


def main() -> int:
    # Configure logging
    configure_logging()

    # Build the database
    stations: dict[Any, Any] = build_database()

    try:
        # Start the main menu
        main_menu(stations=stations)
    except KeyboardInterrupt:
        print("\n\nExiting. Safe travels! 🧳")

    return 0


if __name__ == "__main__":
    sys.exit(main())

"""
main.py

Application Entry Point

This module serves as the starting point for the Greenhouse Control System. It initialises the Qt
application, creates the greenhouse simulation,launches the graphical user interface and starts
the application event loop.

"""
import sys

from PyQt6.QtWidgets import QApplication

from greenhouse import GreenhouseSystem

from gui_v2 import GreenhouseGUI


# Main Application

# This function initialises all major components of the greenhouse system, including the Qt
# application, greenhouse simulation and graphical user interface. It then starts the application's
# event loop, allowing the user to interact with the system.

def main():
    # Creates the Qt application responsible for managing the graphical user interface.
    app = QApplication(sys.argv)

    # Initialises the greenhouse simulation and all supporting system components.
    system = GreenhouseSystem()

    # Creates the main graphical user interface and connect it to the greenhouse simulation.
    window = GreenhouseGUI(system)

    # Displays the main application window.
    window.show()

    # Starts the Qt event loop and keep the application running until it is closed by the user.
    sys.exit(app.exec())

# Executes the application only when this module is run directly.
if __name__ == "__main__":
    main()
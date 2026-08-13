"""
logger.py

Greenhouse Logging Module

This module contains the GreenhouseLogger class, which is responsible for recording environmental
sensor readings and actuator states to a CSV file. The generated log provides a historical
record of greenhouse activity that can be viewed within the application or analysed externally.

"""
import csv
import os

# GreenhouseLogger Class

# This class manages the creation and maintenance of the greenhouse log file. It records sensor
# readings and actuator states during each simulation cycle, providing a historical record
# of the system's operation.

class GreenhouseLogger:

    
    # Initialise Logger
    
    # This constructor prepares the CSV log file used to store greenhouse data. If the file does not
    # already exist, it is created and the appropriate column headings are written to define the log structure.
    
    def __init__(self, filename="greenhouse_log.csv"):

        self.filename = filename

        # Creates a new log file when one does not already exist. The first row contains descriptive column
        # headings for the recorded greenhouse data.

        if not os.path.exists(filename):

            with open(filename, "w", newline="") as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Tick",
                    "House Temp",
                    "House Humidity",
                    "Soil Humidity",
                    "Ambient Temp",
                    "Ambient Humidity",
                    "Ambient Light",
                    "Heater",
                    "Fan",
                    "Lights",
                    "Soil Pump",
                    "Humidity Pump",
                    "Dehumidifier"
                ])

        # Initialises the simulation counter used to identify each recorded log entry.
        self.tick = 0

        
    # Record Greenhouse Data
    
    # This method records one complete snapshot of the greenhouse system during each simulation cycle.
    # The recorded information includes environmental sensor readings and the operating state of every
    # actuator, allowing system behaviour to be reviewed through the generated log file.
        
    def log(self, sensors, controller):

        # Increments the simulation counter so that each log entry can be uniquely identified.

        self.tick += 1

        # Append the latest greenhouse data to the CSV file without modifying any previously recorded entries.

        with open(self.filename, "a", newline="") as file:

            writer = csv.writer(file)

            # Record the current environmental conditions andactuator states as a single row within the log file.

            writer.writerow([

                self.tick,

                sensors["house_temp"],
                sensors["house_humidity"],
                sensors["soil_humidity"],

                sensors["ambient_temp"],
                sensors["ambient_humidity"],
                sensors["ambient_light"],

                controller.heater,
                controller.fan,
                controller.lights,
                controller.soil_pump,
                controller.evap_pump,
                controller.dehumidifier

            ])
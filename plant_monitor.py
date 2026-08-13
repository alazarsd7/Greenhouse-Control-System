"""
plant_monitor.py

Plant Monitoring Module

This module retrieves and formats information about each plant within the greenhouse system.
The returned data is used by the graphical user interface to display plant characteristics,
environmental requirements and current growth progress.

"""

# Retrieve Plant Information

# This function gathers information for every plant currently stored within the greenhouse.
# The collected data is formatted into a list of dictionaries that can be displayed by the user
# interface without requiring direct access to the underlying plant objects.

def get_plant_information(greenhouse):

    # Create a collection to store the formatted information for each plant in the greenhouse.
    plants = []

    # Processes each plant and extract the information required for presentation within the graphical interface.

    for i, plant in enumerate(greenhouse._plants):

        # Store the current plant's environmental requirements and growth information in a structured format.

        plants.append({

            "Plant": f"Plant {i+1}",

            "Growth Score": plant._growth_score,

            "Temperature Range":
                f"{plant._min_temp:.1f} - {plant._max_temp:.1f} °C",

            "Humidity Range":
                f"{plant._min_humidity:.1f} - {plant._max_humidity:.1f} %",

            "Soil Range":
                f"{plant._min_soil_humidity:.1f} - {plant._max_soil_humidity:.1f} %",

            "Light Requirement":
                plant._min_light_time

        })

    # Return the completed collection so it can be displayed elsewhere within the application.
    return plants
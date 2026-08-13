"""
sensors.py

Sensor Reading Module

This module provides a single function for retrieving all environmental sensor readings from
the greenhouse simulation. The collected data is returned in a structured format for use by 
the controller, logger and graphical user interface.

"""

# Read All Sensors

# This function collects the latest readings from every available greenhouse sensor and returns
# the information as a dictionary. The sensor values are used throughout the application for
# environmental monitoring, automatic control and  data logging.

def read_all_sensors(greenhouse):

    # Gathers the latest readings from each simulated sensor and organise them into a dictionary for
    # easy access by other system components.

    return {
        "house_temp": greenhouse.houseTempSensor(),
        "house_humidity": greenhouse.houseHumiditySensor(),
        "soil_humidity": greenhouse.soilHumiditySensor(),
        "ambient_temp": greenhouse.ambientTempSensor(),
        "ambient_humidity": greenhouse.ambientHumiditySensor(),
        "ambient_light": greenhouse.ambientLightSensor(),
        "evap_level": greenhouse.evapTrayWaterLevelSensor(),
    }
"""
config.py

Greenhouse Configuration Module

This module stores all configurable parameters used by the greenhouse control system. 
These settings define the target environmental ranges, actuator behaviour and operating thresholds used
throughout the simulation. Modifying these values allows the greenhouse to be tuned for different
plant requirements without changing the controller logic.

"""

# Temperature Settings

# Defines the acceptable operating temperature range that the controller attempts to maintain
# inside the greenhouse.

MIN_TEMP = 10.0
MAX_TEMP = 25.0

# Hysteresis Settings

# Hysteresis values prevent actuators from rapidly switching on and off by introducing a small
# tolerance around each environmental threshold.

TEMP_HYSTERESIS = 1.0
HUMIDITY_HYSTERESIS = 5.0
SOIL_HYSTERESIS = 3.0
LIGHT_HYSTERESIS = 300

# Humidity Settings

# Define the acceptable air humidity range for maintaining healthy greenhouse conditions.

MIN_HUMIDITY = 50.0
MAX_HUMIDITY = 95.0


# Soil Moisture Settings

# Specify the desired soil moisture range used by the irrigation control system.

MIN_SOIL_HUMIDITY = 50.0
MAX_SOIL_HUMIDITY = 85.0

# Lighting Settings

# Configure the minimum light level required before supplementary greenhouse lighting is activated.

MIN_LIGHT = 1600

# Maximum number of grow lights that can be activated simultaneously.
MAX_LIGHTS = 3

# Ventilation Settings

# Configure the operating speed of the greenhouse ventilation fan.

FAN_SPEED = 10


# Water Tank Settings

# Define the minimum water level before the automatic refill mechanism is activated.

LOW_WATER_LEVEL = 0.20
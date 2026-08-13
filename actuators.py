"""
actuators.py

Actuator Control Module

This module provides a collection of functions for controlling the greenhouse actuators.
Each function operates a specific hardware component, allowing the controller to regulate 
temperature, humidity, lighting and irrigation throughout the
simulation.

"""

# Import configurable actuator settings used by the greenhouse control system.
from config import FAN_SPEED, MAX_LIGHTS

# Heater Control

# These functions enable or disable the greenhouse heating system to maintain the required internal temperature.

def heater_on(greenhouse):

    # Activates the greenhouse heater.

    greenhouse.heaterActuator(True)
    return "ON"


def heater_off(greenhouse):
    greenhouse.heaterActuator(False)
    return "OFF"


# Ventilation Fan Control

# These functions control the external ventilation fan used to reduce greenhouse temperature and
# improve air circulation.

def fan_on(greenhouse):
    
    # Starts the ventilation fan using the configured speed.

    greenhouse.externalFanActuator(True, FAN_SPEED)
    return "ON"


def fan_off(greenhouse):
    greenhouse.externalFanActuator(False, 0)
    return "OFF"


# Dehumidifier Control

# These functions operate the dehumidifier to reduce excessive humidity within the greenhouse environment.

def dehumidifier_on(greenhouse):
    greenhouse.dehumidifierAcuator(True)
    return "ON"


def dehumidifier_off(greenhouse):
    greenhouse.dehumidifierAcuator(False)
    return "OFF"

# Soil Irrigation Control

# These functions control the soil water pump, supplying water whenever soil moisture falls
# below the configured threshold.

def soil_pump_on(greenhouse):
    greenhouse.soilWaterPumpAcutator(True)
    return "ON"


def soil_pump_off(greenhouse):
    greenhouse.soilWaterPumpAcutator(False)
    return "OFF"

# Humidity Pump Control

# These functions operate the evaporation tray water pump, increasing greenhouse humidity when required.
def evap_pump_on(greenhouse):
    greenhouse.evapTrayWaterPumpAcutator(True)
    return "ON"


def evap_pump_off(greenhouse):
    greenhouse.evapTrayWaterPumpAcutator(False)
    return "OFF"

# Lighting Control

# These functions control the greenhouse lighting system to provide sufficient illumination when
# natural light levels are inadequate.

def lights_on(greenhouse):
    greenhouse.lightsAcutator(True, MAX_LIGHTS)
    return "ON"


def lights_off(greenhouse):
    greenhouse.lightsAcutator(False, 0)
    return "OFF"

# Refill Water Tank

# This function refills the greenhouse water tank whenever the controller detects that the water
# level has fallen below the configured minimum threshold.

def refill_water_tank(greenhouse):
    greenhouse.refillWaterTank()
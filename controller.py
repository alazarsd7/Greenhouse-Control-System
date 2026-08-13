"""
    controller.py

    Greenhouse Controller Module

    This module contains the GreenhouseController
    class, which is responsible for monitoring the
    greenhouse environment and automatically
    controlling all actuators based on the current
    sensor readings and configurable threshold
    values. The controller regulates temperature,
    humidity, soil moisture, lighting and water tank
    levels to maintain suitable growing conditions
    for the selected plant profile.

"""

from config import (
    MIN_TEMP,
    MAX_TEMP,
    MIN_HUMIDITY,
    MAX_HUMIDITY,
    MIN_SOIL_HUMIDITY,
    MIN_LIGHT,
    LOW_WATER_LEVEL,
    TEMP_HYSTERESIS,
    HUMIDITY_HYSTERESIS,
    SOIL_HYSTERESIS,
    LIGHT_HYSTERESIS,
)

from actuators import (
    heater_on,
    heater_off,
    fan_on,
    fan_off,
    dehumidifier_on,
    dehumidifier_off,
    soil_pump_on,
    soil_pump_off,
    evap_pump_on,
    evap_pump_off,
    lights_on,
    lights_off,
    refill_water_tank,
)

      
# GreenhouseController Class
        
# This class contains the decision-making logic for the greenhouse simulation. It continuously
# evaluates environmental sensor readings and controls the appropriate actuators to maintain
# the desired growing conditions defined by the
# current plant profile.
    
class GreenhouseController:

    # Initialise Controller
    
    # This constructor initialises the operating state of every greenhouse actuator and loads the
    # default environmental threshold values from the configuration file. These values can later be
    # modified through the graphical user interface when different plant profiles are selected.
    

    def __init__(self):

        # Stores the current operating state of each actuator. These values are updated whenever the
        # controller switches a device ON or OFF.
        self.heater = "OFF"
        self.fan = "OFF"
        self.dehumidifier = "OFF"
        self.soil_pump = "OFF"
        self.evap_pump = "OFF"
        self.lights = "OFF"


        # Loads the default environmental thresholds that will be used by the controller to regulate the
        # greenhouse environment.

        self.min_temp = MIN_TEMP
        self.max_temp = MAX_TEMP

        self.min_humidity = MIN_HUMIDITY
        self.max_humidity = MAX_HUMIDITY

        self.min_soil_humidity = MIN_SOIL_HUMIDITY

        self.min_light = MIN_LIGHT

       

    
    # Update Controller
        
    # This method coordinates the greenhouse control process by calling each individual control
    # function. During every simulation cycle, it evaluates temperature, humidity, soil moisture,
    # lighting and water tank conditions.
     
    def update(self, greenhouse, sensors):

        # Execute each control routine so that every environmental factor is evaluated during the
        # current simulation cycle.

        self.control_temperature(greenhouse, sensors)
        self.control_humidity(greenhouse, sensors)
        self.control_soil(greenhouse, sensors)
        self.control_lighting(greenhouse, sensors)
        self.control_water(greenhouse, sensors)

    # Control Temperature
    
    # This method regulates the greenhouse temperature using the heater and ventilationfan.
    # Hysteresis is applied to prevent rapid switching of the actuators when the
    # temperature fluctuates near the threshold values.
    
    def control_temperature(self, greenhouse, sensors):

        current_temp = sensors["house_temp"]

        # Activates or deactivates the heater whenever the indoor temperature falls below or rises above
        # the configured minimum threshold.

        if self.heater == "OFF" and current_temp < self.min_temp:
            heater_on(greenhouse)
            self.heater = "ON"

        elif self.heater == "ON" and current_temp >= (
             self.min_temp + TEMP_HYSTERESIS
        ):
            heater_off(greenhouse)
            self.heater = "OFF"

        # Controls the ventilation fan to reduce excessive temperatures while preventing unnecessary
        # switching through hysteresis.

        if self.fan == "OFF" and current_temp > self.max_temp:
            fan_on(greenhouse)
            self.fan = "ON"

        elif self.fan == "ON" and current_temp <= (
             self.max_temp - TEMP_HYSTERESIS
        ):
            fan_off(greenhouse)
            self.fan = "OFF"

    # Control Humidity
    
    # This method maintains suitable humidity levels by operating the evaporator pump and dehumidifier.
    # Hysteresis is used to improve stability and reduce repeated actuator switching.
    
    def control_humidity(self, greenhouse, sensors):

        humidity = sensors["house_humidity"]

        # Removes any excess moisture whenever the humidity exceeds the configured maximum level.

        if self.dehumidifier == "OFF" and humidity > self.max_humidity:
            dehumidifier_on(greenhouse)
            self.dehumidifier = "ON"

        elif self.dehumidifier == "ON" and humidity <= (
         self.max_humidity - HUMIDITY_HYSTERESIS
        ):

            dehumidifier_off(greenhouse)
            self.dehumidifier = "OFF"

        # Increase humidity whenever the greenhouse becomes too dry by operating the evaporation
        # pump.
        if self.evap_pump == "OFF" and humidity < MIN_HUMIDITY:
            evap_pump_on(greenhouse)
            self.evap_pump = "ON"

        elif self.evap_pump == "ON" and humidity >= (
            MIN_HUMIDITY + HUMIDITY_HYSTERESIS
        ):
            evap_pump_off(greenhouse)
            self.evap_pump = "OFF"

    # Control Soil Moisture
        
    # This method controls the irrigation pump to maintain adequate soil moisture for healthy
    # plant growth. Hysteresis prevents unnecessary pump activation when soil moisture fluctuates
    # around the threshold.
      
    def control_soil(self, greenhouse, sensors):

        soil = sensors["soil_humidity"]

        # Operates the irrigation pump whenever the soil moisture falls below the configured minimum level.

        if self.soil_pump == "OFF" and soil < self.min_soil_humidity:
            soil_pump_on(greenhouse)
            self.soil_pump = "ON"

        elif self.soil_pump == "ON" and soil >= (
            self.min_soil_humidity + SOIL_HYSTERESIS

        ):
            soil_pump_off(greenhouse)
            self.soil_pump = "OFF"

       
    # Control Lighting
        
    # This method automatically operates the grow lights whenever the ambient light level is insufficient.
    # The lighting threshold can be adjusted according to the selected plant profile.
      
    def control_lighting(self, greenhouse, sensors):

        light = sensors["ambient_light"]

        # Switches the grow lights on or off according to the current ambient light level while applying
        # hysteresis to improve stability.

        if self.lights == "OFF" and light < self.min_light:
            lights_on(greenhouse)
            self.lights = "ON"

        elif self.lights == "ON" and light >= (
            self.min_light + LIGHT_HYSTERESIS
        ):
            lights_off(greenhouse)
            self.lights = "OFF"

       
       
    # Monitor Water Tank
        
    # This method continuously monitors the water level available for the irrigation system. 
    # If the level falls below the minimum threshold, the controller automatically refills the 
    # tank to ensure uninterrupted operation.
      

    def control_water(self, greenhouse, sensors):

        # Automatically refill the water tank whenever the remaining water level becomes critically low.

        if sensors["evap_level"] < LOW_WATER_LEVEL:
            refill_water_tank(greenhouse)
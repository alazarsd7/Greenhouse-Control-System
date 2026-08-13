"""
greenhouse.py

Greenhouse System Module

This module contains the GreenhouseSystem class,which acts as the central manager for the
greenhouse simulation. It coordinates the simulation environment, sensor readings,controller,
plant monitoring and logging system, ensuring that all components work together during
each simulation cycle.

"""

from simulation import (
    RaspberryPiSimulation,
    PlantA,
    PlantB,
    PlantC
)

from sensors import read_all_sensors
from controller import GreenhouseController
from logger import GreenhouseLogger
from plant_monitor import get_plant_information

    
# GreenhouseSystem Class
    
# This class manages the overall greenhouse simulation by coordinating communication between
# the simulation environment, sensors, greenhouse controller, logger and plant monitoring system. 
# It serves as the central interface used by the graphical user interface.
    
class GreenhouseSystem:

    # Initialise Greenhouse System
    
    # This constructor creates and initialises all major components required for the greenhouse
    # simulation, including the simulation environment, controller, logger and default plant profile.
    

    def __init__(self):

        # Creates the greenhouse simulation environment that represents the virtual Raspberry Pi
        # greenhouse used throughout the application.

        self.greenhouse = RaspberryPiSimulation()

        # Loads Plant A as the default plant profile when the application starts. Users can later select
        # a different plant profile from the settings page.

        self.greenhouse._plants.append(PlantA())

        # Initialises the controller, logging system and data containers used to manage and store
        # simulation information.

        self.controller = GreenhouseController()

        self.logger = GreenhouseLogger()

        self.sensor_data = {}

        self.plant_data = []

        
    # Update Greenhouse System
        
    # This method performs one complete simulation cycle. It advances the greenhouse simulation,
    # retrieves the latest sensor readings, updates the controller, records the system state in the
    # log file and refreshes the plant information.
        
    def update(self):

        # Advances the greenhouse simulation before updating all system components with the latest
        # environmental conditions.

        self.greenhouse.tick()

        # Retrieves the latest environmental readings from the simulated greenhouse sensors.

        self.sensor_data = read_all_sensors(self.greenhouse)

        # Allows the controller to evaluate the sensor readings and operate the appropriate actuators.

        self.controller.update(
            self.greenhouse,
            self.sensor_data
        )

        # Record the current greenhouse conditions and actuator states for future monitoring and analysis.

        self.logger.log(
            self.sensor_data,
            self.controller
        )

        # Retrieves the latest plant growth information so that it can be displayed within the graphical
        # user interface.

        self.plant_data = get_plant_information(
            self.greenhouse
        )

    # Set Plant Profile
    
    # This method replaces the current plant with the plant profile selected by the user. The new
    # plant determines the environmental requirements used by the greenhouse controller.
    
    def set_plant(self, plant_name):

        # Removes the existing plant before loading the newly selected profile.
        self.greenhouse._plants.clear()

        # Creates and load the selected plant profile into the greenhouse simulation.
        if plant_name == "Plant A":
            self.greenhouse._plants.append(PlantA())

        elif plant_name == "Plant B":
            self.greenhouse._plants.append(PlantB())

        elif plant_name == "Plant C":
            self.greenhouse._plants.append(PlantC())

    # Getter Methods
        
    # These methods provide controlled access to the latest sensor readings, greenhouse controller
     # and plant information for use by the graphical user interface.
    
    def get_sensor_data(self):
        return self.sensor_data

    def get_controller(self):
        return self.controller

    def get_plants(self):
        return self.plant_data
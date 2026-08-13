# Group Project Simulation

Code that will do simulation of a bunch of external parameters that will affect the running of a greenhouse. The simulation will also include the simulation of the plants themselves and how they react inside a greenhouse

## Recommended Use

The main class to look at would be **RaspberryPiSimulation** as this will run the simulation of the external environment for you. The function you would be most interested in here would be **tick()** which is responsible for advancing the simulation by a single minute at a time. Thus there are 1,440 ticks in a given day with tick zero representing 00:00 and the final tick representing 23:59.

In order to enable you to observe the values produced by the simulation at a reasonable speed it is suggested that you call **time.sleep(0.1)** after the call to **tick()** which will pause the thread for a tenth of a second (meaning 10 ticks will happen a second). Otherwise you will be overloaded with reams of terminal output making it difficult to see if your changes are working correctly.

## What The Simulation Will Simulate

The simulation will simulate the following for all four seasons:
- Ambient Temperature
- Ambient Humidity
- Ambient Light Levels

It will also simulate cloud cover and its associated effects on light and heat.

## Sensors Provided By The Simulation

As you will need to sense your environment in order to determine how good the conditions are for your greenhouse, you have been provided the following sensors:

- **ambientTempSensor()**
    - This will return the current ambient temperature in degrees Celsius outside of the greenhouse.
- **ambientHumiditySensor()**
    - This will return the current humidity in percent outside of the greenhouse. Range is [0,100] representing no moisture in the air to fully moist air respectively.
- **ambientLightSensor()**
    - Will return the amount of light that is visible outside the greenhouse at the moment. Range is [100, 100000] lux. 100 represents darkness during the night. 2000 is the maximum light with 100% cloud cover. 25000, 50000, and 100000 is the maximum ambient light with 0% cloud cover on a winter, spring/autumn, and summer day respectively.
- **houseTempSensor()**
    - Returns the ambient temperature inside the greenhouse.
- **houseHumiditySensor()**
    - Returns the ambient humidity inside the greenhouse.
- **soilHumiditySensor()**
    - Returns the humidity of the soil itself. Range is [0,100] where 0 is completely dry soil and 100 is soil with its full water content
- **evapTrayWaterLevelSensor()**
    - Returns the level of water in the evaporation trays. Will return a value between [0, 1] with the amount of water in the trays. 0 is empty, 1 is full

## Actuators Provided By The Simulation

Once you have gotten to the point of receiving feedback through the sensors it may be necessary to adjust the environment to better suit the needs of the plant life in the greenhouse. You have the following Acutators available to you for this purpose:

- **dehumidifierAcuator(boolean)**
    - Allows you to turn on or off a dehumidifier that would be connected to a relay switch. The dehumidifier will reduce the relative humidity inside the greenhouse.
- **lightsAcutator(boolean, num_lights)**
    - Allows you to turn on or off a set of lights to assist plant growth. you have the option of zero to three lights. Each light will add 800 lumens to the overall lighting in the greenhouse.
- **soilWaterPumpAcutator(boolean)**
    - Allows you to switch on or off a water pump to add water to the soil. This will flow at a constant rate, provided there is water in the water tank. Pay close attention to the soil humidity as an overflow of water here will cause a flood inside the greenhouse
- **evapTrayWaterPumpAcutator(boolean)**
    - Allows you to switch on or off a water pump to add water into the evaporation trays for the purpose of increasing humidity in the house.
- **heaterActuator(boolean)**
    - Allows you to switch on or off a heater that will raise the temperature of the greenhouse. Be aware that raising the temperature will also affect the humidity
- **externalFanActuator(boolean, speed)**
    - Allows you to switch on or off a fan for extracting air out of the greenhouse. also has controllable speed from 1 to 20 with each step representing 100 RPM. This will extract air from the greenhouse and will replace it with ambient air. Will affect both temperature and humidity.
- **refillWaterTank()**
    - If you sense the water tank is getting low on water this function will completely refill it.

## Simulating plants in the greenhouse

A **Plant** class has been provided that will simulate plants once they have been added to the greenhouse. This class is not to be used directly but the factory functions should be used instead: **PlantA()**, **PlantB()**, and **PlantC()**. These will simulate somewhat tougher plants to grow.

It is recommended that you start working with **PlantA()** first as it should be the easiest to control conditions for. Then work your way up to **PlantC()** finally you should experiment with mixing multiple plant types in the same greenhouse to see how well you can get them to grow together.

There is a **_plants** list for storing all of the plants that are being used by the greenhouse in the simulation class. This is where you should add in your plants in order for them to be picked up by the simulation. A maximum of 10 plants can go in here.

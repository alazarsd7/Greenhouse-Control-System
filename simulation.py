# simulation.py
#
# contains all of the code needed to run the simulation for the group project.
# this will simulate a whole bunch of sensors and actuators along with a number
# of external enviornment variables to simulate what the sensors will see
#
# note that the changes in the external environment variables will be controlled
# by randomisation. This will ensure that you will need to read the sensors
# in order to see their values such that you can react to keep everything under control

# imports that will be needed to help get this thing running and also to verify that it is running correctly
from matplotlib import pyplot as plt
import random
import time
import math

# function that will dump out a profile to a graph. needed to visually verify that the patterns are about right
def plotProfile(profile, name, y_label):
    # generate a list of sample numbers for plotting on the x axis
    x_axis = range(1440)

    plt.plot(x_axis[:], profile[:], '-x', markersize=4, color='red', alpha=0.5, label='profile')
    plt.xlabel('minute of day')
    plt.ylabel(y_label)
    plt.legend()
    plt.title(name)
    plt.show()

# simple class that will hold a set of parameters and some basic functionality about plants that will be put in the
# greenhouse itself
class Plant():
    def __init__(self):
        # attributes about the plant and the conditions that it will grow best in
        self._min_humidity = 0.0
        self._max_humidity = 0.0
        self._min_temp = 0.0
        self._max_temp = 0.0
        self._min_light_time = 0
        self._soil_moisture_draw_rate = 0.0
        self._min_soil_humidity = 0.0
        self._max_soil_humidity = 0.0
        self._light_time_last_24_hours = 0

        # will simulate a growth score for the plant. We will use this to track how well the plant is kept within its desired
        # limits. Will start at 1000 and will reduce this by 1 for every parameter on each tick that is out of the desired range
        self._growth_score = 1000

    def updateGrowthScore(self, house_humidity, house_temp, soil_humidity, total_light):
        # check to see if we should update the growth score positively
        increment_growth_score = True

        # if the humidity is out of the required range then reduce the growth score
        if house_humidity < self._min_humidity or house_humidity > self._max_humidity:
            self._growth_score -= 1
            increment_growth_score = False

        # if the temperature is out of the required range then reduce the growth score
        if house_temp < self._min_temp or house_temp > self._max_temp:
            self._growth_score -= 1
            increment_growth_score = False

        # if the soil humidity is out of the required range then reduce the growth score
        if soil_humidity < self._min_soil_humidity or soil_humidity > self._max_soil_humidity:
            self._growth_score -= 1
            increment_growth_score = False

        # if the required light time has reduced below the minimum level in the last 24 hours then reduce
        # the growth score
        if total_light < 1600.0:
            self._light_time_last_24_hours -= 1
        else:
            self._light_time_last_24_hours += 1

        if self._light_time_last_24_hours < self._min_light_time:
            self._growth_score -= 1
            increment_growth_score = False

        # if the growth score has not been negatively affected then increment it by 1
        if increment_growth_score:
            self._growth_score += 1


# factory function that will produce a plant that will grow well in moderate conditions such as the environment that we
# have laid out in the simulation
def PlantA():
    # the generated plant that we are going to return to the caller
    plant = Plant()

    # set this to something that would grow reasonably well in moderate conditions
    plant._min_humidity = 50.0
    plant._max_humidity = 95.0
    plant._min_temp = 10.0
    plant._max_temp = 25.0
    plant._min_soil_humidity = 50.0
    plant._max_soil_humidity = 95.0
    plant._min_light_time = 480

    # default the light time in the last 24 hours to something that would get past the initial 8 hours of the simulation
    plant._light_time_last_24_hours = 960

    # set the moisture draw rate of the plant as well. it will draw water out of the soil at this rate and will evaporate
    # water into the air at this rate as well.
    plant._soil_moisture_draw_rate = 0.001

    # return the plant to the caller
    return plant

# factory function that will produce a plant that will only grow well in warmer conditions than would be experienced here
# this would be a reasonable test of how well a greenhouse is maintained
def PlantB():
    plant = Plant()

    # set this to something that requires warmer conditions and lower humidity to grow
    plant._min_humidity = 30.0
    plant._max_humidity = 80.0
    plant._min_temp = 15.0
    plant._max_temp = 30.0
    plant._min_soil_humidity = 40.0
    plant._max_soil_humidity = 80.0
    plant._min_light_time = 480

    # default the light time in the last 24 hours to something that would get past the initial 8 hours of the simulation
    plant._light_time_last_24_hours = 960

    # set the moisture draw rate of the plant as well. it will draw water out of the soil at this rate and will evaporate
    # water into the air at this rate as well.
    plant._soil_moisture_draw_rate = 0.002

    # return the plant when finished
    return plant

# factor function that will produce a plant that will only grow well in very warm and arid conditions. This would be an extreme
# case and would push greenhouse management to its limits (we hope)
def PlantC():
    plant = Plant()

    # set this to something that requires warmer conditions and lower humidity to grow
    plant._min_humidity = 15.0
    plant._max_humidity = 65.0
    plant._min_temp = 18.0
    plant._max_temp = 35.0
    plant._min_soil_humidity = 30.0
    plant._max_soil_humidity = 60.0
    plant._min_light_time = 480

    # default the light time in the last 24 hours to something that would get past the initial 8 hours of the simulation
    plant._light_time_last_24_hours = 960

    # set the moisture draw rate of the plant as well. it will draw water out of the soil at this rate and will evaporate
    # water into the air at this rate as well.
    plant._soil_moisture_draw_rate = 0.0001

    # return the plant when finished
    return plant


# class that will store profiles for each of the external variables
# and will be able to alter them with some randomisation to provide a variance in days.
# note that the profiles here will simulate the kind of weather and patterns that would
# be considered resonable for Dublin, Ireland.
class ExternalVariableProfiles():
    def __init__(self):
        # define empty lists for the profiles for a summer, winter, and transistion day. Transistion will substitute
        # for spring and autumn as they have relatively similar profiles.
        self._summer_temp_profile = []
        self._winter_temp_profile = []
        self._transition_temp_profile = []

        # define empty lists for the humidity profiles
        self._summer_humidity_profile = []
        self._winter_humidity_profile = []
        self._transition_humidity_profile = []

        # define empty lists for the light profiles
        self._summer_light_profile = []
        self._winter_light_profile = []
        self._transition_light_profile = []

        # call the helper functions to initialise the lists for us
        self.initProfiles()

        # will hold a profile for the amount of water than can be held by air of various temperatures. this will be done in
        # single degrees from 0 upto 30 and is extrapolated from the data given at. The unit value here is g/m^3
        #
        # https://www.engineeringtoolbox.com/maximum-moisture-content-air-d_1403.html retrieved (2021-03-15)
        #
        # the values listed here are the result of the air humidty python file experiments
        # to make things easier we will assume that the green house is 1 m^3 in volume to prevent the need to convert up or down
        self._air_moisture_content = [
            4.89, 5.2, 5.53, 5.88, 6.25, 6.65, 7.07, 7.51, 7.99, 8.5,
            9.03, 9.61, 10.21, 10.86, 11.55, 12.28, 13.06, 13.88, 14.76, 15.7,
            16.69, 17.75, 18.87, 20.06, 21.33, 22.68, 24.12, 25.65, 27.27, 29, 30.83]

    # function that will generate a pattern for light that will follow the pattern shown at
    # https://www.solarreviews.com/blog/peak-sun-hours-explained
    def generateSunlightPattern(self, start, middle, end, minimum, maximum):
        # the pattern to return to the caller initialise it for the moment with zeros so we can observe what the pattern is doing
        pattern = []
        for i in range(1440):
            pattern.append(minimum)

        # figure out how many steps it would take to minimum to maximum and the gap that needs to be made on each step and generate
        # a list of the additons on each step
        steps = middle - start
        average = (maximum - minimum) / steps
        additions = []

        # the way to generate a upward curve is to assume that we will start out at twice the average step and will
        # gradually reduce the step size to zero when we get to the middle
        step_size = average * 2.0
        reduction = step_size / (middle - start - 1)
        additions.append(step_size)
        for i in range(start + 1, end):
            step_size -= reduction
            additions.append(step_size)

        # add the generated additions to the pattern to generate the curve
        for i in range(start, end - 1):
            pattern[i] = pattern[i - 1] + additions[i - start]

        # return the pattern to the caller
        return pattern

    # refactored helper function that will take in a minimum, maximum, ramp up time, ramp down time, and ramp lengths
    # to generate a linear profile for whatever external variables we require. will assume that profiles will be
    # 1,440 elements long. this will ramp up to the maximum then back down to the mimimum in a linear fashion
    def generateLinearProfileMinMaxMin(self, minimum, maximum, ramp_up_start, ramp_up_end, ramp_down_start, ramp_down_end):
        # profile to be returned
        profile = []

        # fill out all elements to begin with with the mimimum value
        for i in range(1440):
            profile.append(minimum)

        # do the ramp up phase to the maximum
        increase = (maximum - minimum) / (ramp_up_end - ramp_up_start)
        for i in range(ramp_up_start, ramp_up_end):
            profile[i] = profile[i-1] + increase

        # do the holding phase
        for i in range(ramp_up_end, ramp_down_start):
            profile[i] = profile[i-1]

        # do the ramp down phase back to the minimum
        decrease = (maximum - minimum) / (ramp_down_end - ramp_down_start)
        for i in range(ramp_down_start, ramp_down_end):
            profile[i] = profile[i-1] - decrease

        # return the profile to the caller
        return profile

    # function that does a similar job to generateLinearProfileMinMaxMin but goes the opposite way. starts at a max
    # linearly descends to a min and then holds before linearly assending back to a max
    def generateLinearProfileMaxMinMax(self, minimum, maximum, ramp_down_start, ramp_down_end, ramp_up_start, ramp_up_end):
        # profile to be returned
        profile = []

        # fill out all elements to begin with with the mimimum value
        for i in range(1440):
            profile.append(maximum)

        # do the ramp down phase back to the minimum
        decrease = (maximum - minimum) / (ramp_down_end - ramp_down_start)
        for i in range(ramp_down_start, ramp_down_end):
            profile[i] = profile[i-1] - decrease

        # do the holding phase
        for i in range(ramp_down_end, ramp_up_start):
            profile[i] = profile[i-1]

        # do the ramp up phase to the maximum
        increase = (maximum - minimum) / (ramp_up_end - ramp_up_start)
        for i in range(ramp_up_start, ramp_up_end):
            profile[i] = profile[i-1] + increase

        # return the profile to the caller
        return profile

    # helper furnction that will initialse the temperature profiles
    def initProfiles(self):
        # generate temperature profiles using the profile generators
        self._summer_temp_profile = self.generateLinearProfileMinMaxMin(15, 25, 420, 780, 1080, 1440)
        self._winter_temp_profile = self.generateLinearProfileMinMaxMin(0, 6, 480, 600, 900, 1020)
        self._transition_temp_profile = self.generateLinearProfileMinMaxMin(7, 14, 450, 660, 960, 1140)

        # generate humidity profiles using the profile generators generally speaking humidity will be lower in summer
        # due to the higher temperatures (warmer air can carry more moisture than colder air)
        self._summer_humidity_profile = self.generateLinearProfileMaxMinMax(40, 60, 420, 780, 1080, 1440)
        self._winter_humidity_profile = self.generateLinearProfileMaxMinMax(85, 95, 480, 600, 900, 1020)
        self._transition_humidity_profile = self.generateLinearProfileMaxMinMax(65, 80, 450, 660, 960, 1140)

        # generate the light levels profiles using the profile generators. These will assume that every days is going
        # to be sunny. Cloud cover will drasically reduce the sunlight level and we may factor this in at a later stage
        # we will assume during the nights that we are in Dublin and street lighting and such will give a small bit of
        # background light.
        #
        # while the figures in the attached reference are not measured in lux but solar radiation we will use them as
        # a decent approxiation to sunlight brightness
        # https://www.met.ie/climate/what-we-measure/sunshine#collapsemeasuringsunshine
        #self._summer_light_profile = self.generateLinearProfileMinMaxMin(100, 100000, 420, 780, 1080, 1440)
        #self._winter_light_profile = self.generateLinearProfileMinMaxMin(100, 25000, 480, 600, 900, 1020)
        #self._transition_light_profile = self.generateLinearProfileMinMaxMin(100, 50000, 450, 660, 960, 1140)
        self._summer_light_profile = self.generateSunlightPattern(420, 780, 1080, 100, 100000)
        self._winter_light_profile = self.generateSunlightPattern(480, 600, 900, 100, 25000)
        self._transition_light_profile = self.generateSunlightPattern(450, 660, 960, 100, 50000)

    # will generate and return random profile for the temperature. for now it will just return a copy of the profile
    # but later version will complicate it a bit further. we take in a choice here so we can use similar profiles
    # across the board. e.g. we shouldn't mix summer and winter profiles together
    def generateTemperatureProfile(self, choice):
        # temperature profile that will be returned to the caller and the offsets to the minimum and maximum
        profile = []
        min_offset = random.uniform(-3, 3)
        max_offset = random.uniform(-3, 3)

        # for now pick a profile at random, copy it, and return it
        if choice == 0:
            profile = self.generateLinearProfileMinMaxMin(15 + min_offset, 25 + max_offset, 420, 780, 1080, 1440)
        elif choice == 1:
            profile = self.generateLinearProfileMinMaxMin(0 + min_offset, 6 + max_offset, 480, 600, 900, 1020)
        elif choice == 2:
            profile = self.generateLinearProfileMinMaxMin(7 + min_offset, 14 + max_offset, 450, 660, 960, 1140)

        # return the profile
        return profile

    # will generate and return a random profile for the humidity
    def generateHumidityProfile(self, choice):
        # temperature profile that will be returned to the caller
        profile = []
        min_offset = random.uniform(-10, 10)
        max_offset = random.uniform(-10, 10)

        # for now pick a profile at random, copy it, and return it
        if choice == 0:
            profile = self.generateLinearProfileMaxMinMax(40 + min_offset, 60 + max_offset, 420, 780, 1080, 1440)
        elif choice == 1:
            profile = self.generateLinearProfileMaxMinMax(75 + min_offset , min(100, 95 + max_offset), 480, 600, 900, 1020)
        elif choice == 2:
            profile = self.generateLinearProfileMaxMinMax(60 + min_offset, 80 + max_offset, 450, 660, 960, 1140)

        # return the profile
        return profile

    # will generate and return a random profile for the light
    def generateLightProfile(self, choice):
        # temperature profile that will be returned to the caller and the offset of the maximum. we don't offset the minimum
        # as night darkness in each season is pretty consistent
        profile = []
        max_offset = random.uniform(-10000, 10000)

        # for now pick a profile at random, copy it, and return it
        if choice == 0:
            profile = self.generateSunlightPattern(420, 750, 1080, 100, min(100000, 100000 + max_offset))
        elif choice == 1:
            profile = self.generateSunlightPattern(480, 690, 900, 100, 25000 + max_offset)
        elif choice == 2:
            profile = self.generateSunlightPattern(450, 705, 960, 100, 50000 + max_offset)

        # return the profile
        return profile

# class that will make up the simulation of the raspberry pi itself including all of its sensors and acutators
class RaspberryPiSimulation():
    # constructor for the class
    def __init__(self):
        # set the current external environment variables to nothing for now as they will be initialised later
        self._ambient_temp = 0.0
        self._ambient_humidity = 0.0
        self._ambient_light = 0.0
        self._soil_humidity = 0.0
        self._soil_temperature = 0.0

        # temperature and humidity in the greenhouse itself
        self._house_temp = 0.0
        self._house_humidity = 0.0
        self._house_air_moisture = 0.0

        # set default values for the state of the actuators if they are on or off
        self._exhaust_fan_state = False
        self._water_pump_soil_state = False
        self._water_pump_evaporation_tray_state = False
        self._dehumidifier_state = False
        self._heater_state = False
        self._lighting_state = False

        # set default values for the exhaust fan speed, heating power, and artificial lighting level
        self._exhaust_fan_speed = 0.0
        self._additional_light = 0.0

        # set default values for the water levels. all values here will be in litres
        self._water_tank_maximum_litres = 5.0
        self._water_tank_level_litres = 5.0
        self._water_soil_maximum_litres = 2.5
        self._water_soil_current_litres = 1.25
        self._water_evap_tray_maximum_litres = 0.5
        self._water_evap_tray_current_litres = 0.0
        self._water_overflow_current_litres = 0.0

        # the current tick in the simulation that will be used to determine how the variables will change over time
        # the first tick of a day will represent 00:00 while the last tick will represent 23:59. we start this at
        # -1 so on the first tick the profiles will be generated randomly instead of having to duplicate code here
        self._current_tick = 0

        # reference to a profiles object that we will need to randomise our days. we will also have a reference to the
        # current profiles that are being used to represent a day
        self._profiles = ExternalVariableProfiles()
        self._current_light_profile = []
        self._current_temp_profile = []
        self._current_humidity_profile = []

        # is this the first tick of teh simulation. we will use this to do some initialisation on the first tick that
        # won't be needed later
        self._first_time = True

        # the list of plants objects that are currently in this greenhouse and the maximum number of plants
        # the greenhouse can take
        self._plants = []
        self._max_plants = 10

        # a percentage of the amount of cloud cover that is in the simulation. We will use this to simulate blocking of the
        # ambient light during the day. 0 will represent no cover, 1 will represent complete cover. change will cover how
        # much change there will be in the next hour while steps will cover how many steps are left before the next
        # random generation
        self._cloud_cover = 0.0
        self._cloud_change = 0.0
        self._cloud_steps = 0

        # the choice of season will be randomised to begin with. but we will stick to the same season all the way through
        # a simulation
        self._random_choice = random.randint(0, 2)

    # helper function that will update the water tank and soil and evaporation tray water levels.
    def updateWaterLevels(self):
        # if the soil water pump is on add in 0.025 litres on a tick provided there is more than 0.05 of a litre in there
        if self._water_pump_soil_state and self._water_tank_level_litres > 0.05:
            self._water_soil_current_litres += 0.025
            self._water_tank_level_litres -= 0.025

        # if the evap tray water pump is on add in 0.025 litres on a tick provided tehre is more than 0.05 of a litre in there
        if self._water_pump_evaporation_tray_state and self._water_tank_level_litres > 0.05:
            self._water_evap_tray_current_litres += 0.025
            self._water_tank_level_litres -= 0.025

        # if either the soil or the evap tray goes beyond the maximum then add it into the overflow and effectively
        # flood the greenhouse
        if self._water_soil_current_litres > self._water_soil_maximum_litres:
            self._water_overflow_current_litres += self._water_soil_current_litres - self._water_soil_maximum_litres
            self._water_soil_current_litres = self._water_soil_maximum_litres
        if self._water_evap_tray_current_litres > self._water_evap_tray_maximum_litres:
            self._water_overflow_current_litres += self._water_evap_tray_current_litres - self._water_evap_tray_maximum_litres
            self._water_evap_tray_current_litres = self._water_evap_tray_maximum_litres

    # helper function that will update the ambient temperature in response to light levels
    def updateAmbientTemp(self):
        # in order to simulate the effect of cloud cover we will need a copy of the ambient light. assuming the ambient light
        # is above 2000 lumens apply the effects of cloud cover
        ambient_with_cloud = self._ambient_light
        if ambient_with_cloud > 2000.0:
            ambient_with_cloud = (ambient_with_cloud - 2000.0) * (1.0 - self._cloud_cover) + 2000.0

        # calculations for the greenhouse temperature in relation to the conditions
        if not self._heater_state and ambient_with_cloud < 2000.0 and self._house_temp < self._ambient_temp:
            # the green house is colder can the outside ambient temperature so it should start to heat up
            # take the scaled difference of the temperature and add it to the house temperature
            scaled_difference = (self._ambient_temp - self._house_temp) / 10.0
            self._house_temp += scaled_difference

            # if we are within 0.1 of a degree of the ambient temperature then set this to the ambient to prevent wasted
            # calculations that will make negligible difference
            if self._house_temp > self._ambient_temp - 0.05:
                self._house_temp = self._ambient_temp

        elif not self._heater_state and ambient_with_cloud < 2000.0 and self._house_temp > self._ambient_temp:
            # we have an overcast or low light situation so the greenhouse should start to cool.
            # the rate of cooling should be dependant on the current temperature difference and
            # should naturally cool slower in a smaller temperature difference
            # figure out the current temperature difference between the house and ambient, scale this and subtract it
            # from the house temperature
            scaled_difference = (self._house_temp - self._ambient_temp) / 100.0
            self._house_temp -= scaled_difference

            # if we are within 0.1 of a degree of the ambient temperature then set this to the ambient to prevent wasted
            # calculations that will make negligible difference
            if self._house_temp < self._ambient_temp + 0.05:
                self._house_temp = self._ambient_temp
        elif not self._heater_state and ambient_with_cloud >= 2000.0:
            # we have a decent lighting situation and the possibility for the house to warm up.
            # the rate of heating should be dependant on the current temperature difference and
            # should get harder to warm up as the temperature difference increases we will default
            # the heating resistance ot 0 degrees for now
            heating_resistance = 0.0

            # if the house temp is above the ambient temp then put in a scaled heating resistance. this
            # should state the number of degrees that need to be overcome in order to increase the temperature
            # of the greenhouse we will try to limit this to a maximum of 15 degrees above ambient
            if self._house_temp > self._ambient_temp:
                heating_resistance = min(self._house_temp - self._ambient_temp, 15.0)

            # based on the lighting level there should be a heating power. at 100000 lumens it should
            # be 15 degrees above ambient but at 2000 lumens it should be minimal
            heating_power = (ambient_with_cloud - 2000.0) * 15.0 / 98000.0

            # if the power is greater than the resistance increase the temperature of the house by the scaled
            # difference between the power and resistance
            if heating_power > heating_resistance:
                self._house_temp += (heating_power - heating_resistance) / 50.0
        elif self._heater_state and ambient_with_cloud < 2000.0:
            # we don't have much in the way of ambient light so the maximum heating power we can add in here will be the same
            # as if we had a full 100,000 lumens of light on the greenhouse itself
            heating_resistance = 0.0
            if self._house_temp > self._ambient_temp:
                heating_resistance = min(self._house_temp - self._ambient_temp, 15.0)
            heating_power = 15.0

            # if the power is greater than the resistance increase the temperature of hte house by the scaled
            # difference between the power and restance
            if heating_power > heating_resistance:
                self._house_temp += (heating_power - heating_resistance) / 50.0
        elif self._heater_state and ambient_with_cloud >= 2000.0:
            # as we have both the heating effect of the light and the heater then we can push the greenhouse temps much higher
            # we will assume the heater and the light can add a maximum of 15 degrees each to the greenhouse temp above ambient
            heating_resistance = 0.0
            if self._house_temp > self._ambient_temp:
                heating_resistance = min(self._house_temp - self._ambient_temp, 30.0)
            heating_power = 15.0
            heating_power += (ambient_with_cloud - 2000.0) * 15.0 / 98000.0

            # if the power is greather than the resistance increase the temperature of the house by the scaled difference
            # between the power and resistance
            if heating_power > heating_resistance:
                self._house_temp += (heating_power - heating_resistance) / 50.0

    # helper function that will calculate the relative humidity given the moisture level and the current temperature
    def calculateRelativeHumidity(self, temp, air_moisture):
        # first we need the floor and the bit after the decimal point to do a linear interpolation between
        # two values in order to figure out the maximum moisture content of the air
        index = min(29, max(0, int(math.floor(temp))))
        remainder = temp - index
        value = (1.0 - remainder) * self._profiles._air_moisture_content[index] + remainder * self._profiles._air_moisture_content[index + 1]

        # return the calculated value which is the current moisture level divided by the maximum multiplied by 100
        return 100 * air_moisture / value

    # helper function will calulate the air moisture given the temperature and relative humidity
    def calculateAirMoisture(self, temp, relative_humidity):
        # we need the floor and the bit after the decimal point to do a linear interpolation between two values
        # in order to figure out the maximum moisture content of the air
        index = min(29, max(0, int(math.floor(temp))))
        remainder = temp - index
        value = (1.0 - remainder) * self._profiles._air_moisture_content[index] + remainder * self._profiles._air_moisture_content[index + 1]

        # return the amount of moisture that should be in the air at this temperature
        return value * relative_humidity / 100

    # helper function that will update the humidty levels of the house in response to the temperature, outside humidty,
    # and evaporation trays
    def updateHumidityValues(self):
        # see what the house humidity is relative to the ambient humidity
        if self._house_humidity > self._ambient_humidity:
            # if the relative humidity in the house is higher than outside then over time the humidity in the house will reduce
            # to match that of the outside. we will assume that air leakage and ventilation will be at a constant rate to reduce
            # the air moisture by 0.01 every minute
            self._house_air_moisture -= 0.01

        elif self._house_humidity < self._ambient_humidity:
            # if the relative humidity in the house is lower than outside then over time the humidity in the house will increase
            # to match that of the outside. we will assume that air leakage adn ventaliation will be at a constant rate to increase
            # the air moisture by 0.01 every minute
            self._house_air_moisture += 0.01

        # if the dehumidifier is active then we should pull out moisture from the air at a constant rate. it should be quicker
        # than the natural rate above to make sure it actually makes a difference
        if self._dehumidifier_state:
            self._house_air_moisture -= 0.02

        # if the evaporation trays have water in them we should add moisture to the air at a constant rate. This should be quicker
        # than the natural rate so we can bump the humidity higher than ambient
        if self._water_evap_tray_current_litres > 0.02:
            self._house_air_moisture += 0.02
            self._water_evap_tray_current_litres -= 0.02

        # once all of the effects have been made then we will need to update the relative humidity of the house for the purposes
        # of the sensor
        self._house_humidity = self.calculateRelativeHumidity(self._house_temp, self._house_air_moisture)

    # helper function that will apply the effects of the external fan to the greenhouse. What this will do is replace the air
    # in the greenhouse with the air outside. Thus the ambient temp and humidity in the greenhouse itself should equalise with
    # that of the outside
    def applyFanEffects(self):
        # the effects should only be applied if the fan is on and the fan speed is above 0 RPM
        if self._exhaust_fan_state and self._exhaust_fan_speed > 0.0:
            # if the house temp is higher then reduce the temp at a constant rate relative to the fan speed unti it
            # levels out
            if self._house_temp > self._ambient_temp:
                self._house_temp -= 0.01 * self._exhaust_fan_speed / 20.0
                if self._house_temp - self._ambient_temp < 0.01:
                    self._house_temp = self._ambient_temp

            # if the house temp is lower then increase the temp at a constant rate relative to the fan speed until it
            # levels out
            if self._house_temp < self._ambient_temp:
                self._house_temp += 0.01 * self._exhaust_fan_speed / 20.0
                if self._ambient_temp - self._house_temp < 0.01:
                    self._house_temp = self._ambient_temp

            # if the current humidity is higher than the humidity outside then reduce the humidity at a constant rate
            # until it levels out
            if self._house_humidity > self._ambient_humidity:
                self._house_humidity -= 0.02 * self._exhaust_fan_speed / 20.0
                if self._house_humidity - self._ambient_humidity < 0.02:
                    self._house_humidity = self._ambient_humidity

            # if the current humidity is lower than the humidity outside then increase the humidity at a constant rate
            # until it levels out
            if self._house_humidity < self._ambient_humidity:
                self._house_humidity += 0.02 * self._exhaust_fan_speed / 20.0
                if self._ambient_humidity - self._house_humidity < 0.02:
                    self._house_humidity = self._ambient_humidity

            # as the fan is forcefully adjusting the humidity update the air moisture levels to match what the fan has produce
            self._house_air_moisture = self.calculateAirMoisture(self._house_temp, self._house_humidity)

    # helper function that will update all of the plants growth scores and will apply the effects the plants have on the environment
    def updateGrowthScores(self):
        # iterate through the list of plants and update their scores
        for i in range(len(self._plants)):
            self._plants[i].updateGrowthScore(self._house_humidity, self._house_temp, self._soil_humidity, self._ambient_light + self._additional_light)

            # reduce the soil water content by the draw rate of this plant and increase the air moisture by the same amount
            # the reason for the division of 1000 on the water in the soil is due to the difference in units. soil is using
            # litres whereas air is using grams. water density is 1g per cm^3 so the thousand is good.
            self._water_soil_current_litres -= self._plants[i]._soil_moisture_draw_rate / 1000.0
            self._house_air_moisture += self._plants[i]._soil_moisture_draw_rate

        # once the growth scores of the plants have been updated then update the relative humidity of the air as there will
        # be additional moisture in there now
        self._house_humidity = self.calculateRelativeHumidity(self._house_temp, self._house_air_moisture)
        self._soil_humidity = 100.0 * (self._water_soil_current_litres / self._water_soil_maximum_litres)

    # helper function that will update the cloud cover for the simulation. This will mainly affect the light and heat
    # throughout the day
    def updateCloudCover(self):
        # if the steps are at zero then generate the next pattern/change
        if self._cloud_steps == 0:
            self._cloud_steps = 60
            self._cloud_change = random.uniform(-1, 1)

        # update the cloud coverage based on an average and decrement the steps
        self._cloud_cover += self._cloud_change / 60
        self._cloud_steps -= 1

        # if the cloud coverage goes below zero or above one then clamp it
        if self._cloud_cover < 0.0:
            self._cloud_cover = 0.0
        elif self._cloud_cover > 1.0:
            self._cloud_cover = 1.0

    # function that will allow a direct setting of the soil humidity. This should only be used before the first tick is called
    def setSoilWaterContent(self, water_content):
        self._water_soil_current_litres = water_content
        self._soil_humidity = 100.0 * (self._water_soil_current_litres / self._water_soil_maximum_litres)

    # function that will execute a tick in the simulation. A tick in this case will be a period of 1 minute of time
    # thus 1,440 ticks will represent and entire day
    #
    # time.sleep(0.1) pause for 1/10th of a second meaning you have 10 ticks a second 1/n
    def tick(self):
        # if we have hit the boundary for a day then generate a new random profile to make it interesting
        if self._current_tick % 1440 == 0:
            self._current_temp_profile = self._profiles.generateTemperatureProfile(self._random_choice)
            self._current_humidity_profile = self._profiles.generateHumidityProfile(self._random_choice)
            self._current_light_profile = self._profiles.generateLightProfile(self._random_choice)

            # if this is teh very first tick then do some initialisation of some other variables while we are here
            if self._first_time:
                # set the temp and humidity of the greenhouse to that of the current variables in the profile
                self._house_temp = self._current_temp_profile[0]
                self._house_humidity = self._current_humidity_profile[0]
                self._house_air_moisture = self.calculateAirMoisture(self._house_temp, self._house_humidity)

                # prevent this from being used again
                self._first_time = False

            # reset teh current tick
            self._current_tick = 0

        # update the current ambient values to reflect what is in the current profiles
        self._ambient_temp = self._current_temp_profile[self._current_tick]
        self._ambient_humidity = self._current_humidity_profile[self._current_tick]
        self._ambient_light = self._current_light_profile[self._current_tick]

        # update the water levels and the ambient temperature
        self.updateWaterLevels()
        self.updateAmbientTemp()
        self.updateHumidityValues()
        self.applyFanEffects()
        self.updateCloudCover()

        # once all of the effects have been applied to the greenhouse environment see how they affect the plants
        # in the greenhouse itself.
        self.updateGrowthScores()

        # update the soil humidity in response to the changes in the water levels
        self._soil_humidity = 100.0 * (self._water_soil_current_litres / self._water_soil_maximum_litres)

        # increment the tick after updating the simulation details
        self._current_tick += 1

    # function that will simulate a temperature sensor and will return the current temperature value
    def ambientTempSensor(self):
        return self._ambient_temp

    # function that will simulate a humidity sensor and will return the current humidity value
    def ambientHumiditySensor(self):
        return self._ambient_humidity

    # function that will simulate a light sensor and will return the current light value
    def ambientLightSensor(self):
        return self._ambient_light

    # function that will simulate a temperature sensors for the temperature inside the house
    def houseTempSensor(self):
        return self._house_temp

    # function that will simulate a humidity sensor for the humidity inside the house
    def houseHumiditySensor(self):
        return self._house_humidity

    # function that will simulate a soil humidity sensor and will return the current soil humidity value
    def soilHumiditySensor(self):
        return self._soil_humidity

    # function that will simulate a water level sensor in the evaporation tray
    def evapTrayWaterLevelSensor(self):
        return self._water_evap_tray_current_litres / self._water_evap_tray_maximum_litres

    # acutator for the dehumidifer
    def dehumidifierAcuator(self, state):
        self._dehumidifier_state = state

    # acuator for the lights in the greenhouse itself. will allow for a maximum of three lights as it assumed each
    # light will output 800 lux of light. we will also assume that the lighting will be LED lighting so it will
    # throw out light but it will not affect air temperature in any way
    def lightsAcutator(self, state, num_lights):
        # take a copy of the state and limit the amount of lights that can be entered
        self._lighting_state = state
        num_lights = min(num_lights, 3)
        num_lights = max(num_lights, 0)

        # set the amount of additional light based on how many lights are required
        self._additional_light = 800.0 * num_lights

    # function that will simulate a water pump for the soil. function will switch it on or off depending on the value provided
    def soilWaterPumpAcutator(self, state):
        self._water_pump_soil_state = state

    # function that will simulate a water pump for the evaporation tray. function will switch it on or off depending on the value
    # provided
    def evapTrayWaterPumpAcutator(self, state):
        self._water_pump_evaporation_tray_state = state

    # function that will simulate a heater acutator. function will switch it on or off
    def heaterActuator(self, state):
        self._heater_state = state

    # function that will simulate an external fan, first argument is on or off, second argument is the speed control
    # levels from 1 to 10 each representing that * 100 RPM
    def externalFanActuator(self, state, speed):
        self._exhaust_fan_state = state
        if state:
            self._exhaust_fan_speed = speed * 100.0
        else:
            self._exhaust_fan_speed = 0.0

        # make sure the fan speed is in the required range
        if self._exhaust_fan_speed < 0.0:
            self._exhaust_fan_speed = 0.0
        if self._exhaust_fan_speed > 2000.0:
            self._exhaust_fan_speed = 2000.0

    # function that will simulate the refilling of the water tank
    def refillWaterTank(self):
        self._water_tank_level_litres = self._water_tank_maximum_litres

# test function that will run a simulation of the water levels to see if they work. We will visually verify if the numbers are
# in the right ball park
def testWaterLevels():
    # get a simulation object and throw out the current levels
    simulation = RaspberryPiSimulation()
    print('initial levels', simulation._water_tank_level_litres, simulation._water_soil_current_litres, simulation._water_evap_tray_current_litres, simulation._water_overflow_current_litres)

    # run the update water levels 10 times with nothing switched on. The levels should not change
    print('both pumps off')
    for i in range(10):
        simulation.updateWaterLevels()
        print(i, simulation._water_tank_level_litres, simulation._water_soil_current_litres, simulation._water_evap_tray_current_litres, simulation._water_overflow_current_litres)

    # run the test again with the water pump for the soil on
    print('soil pump on')
    simulation._water_pump_soil_state = True
    for i in range(10):
        simulation.updateWaterLevels()
        print(i, simulation._water_tank_level_litres, simulation._water_soil_current_litres, simulation._water_evap_tray_current_litres, simulation._water_overflow_current_litres)

    # run the test again with the water pump for the evaporation trays on
    print('evap tray pump on')
    simulation._water_pump_evaporation_tray_state = True
    for i in range(10):
        simulation.updateWaterLevels()
        print(i, simulation._water_tank_level_litres, simulation._water_soil_current_litres, simulation._water_evap_tray_current_litres, simulation._water_overflow_current_litres)

    # run the test for longer to see if we can go beyond the limits of both and cause an overflow
    print('overflow and low water tank level test')
    simulation._water_pump_evaporation_tray_state = True
    for i in range(100):
        simulation.updateWaterLevels()
        print(i, simulation._water_tank_level_litres, simulation._water_soil_current_litres, simulation._water_evap_tray_current_litres, simulation._water_overflow_current_litres)

# test function to run a simulation of the ambient temp and how it reacts to the light levels
def testAmbientTemps():
    # get a simulation object ot test
    simulation = RaspberryPiSimulation()

    # first we will test the situation where there is little ambient light but the ambient temperature has picked up
    # this should increase rapidly with a large difference in temperature and increase slowly with a small difference
    # in temperature
    simulation._ambient_temp = 15.0
    simulation._house_temp = 10.0
    simulation._ambient_light = 100.0
    print('heating test in low ambient light')
    for i in range(50):
        simulation.updateAmbientTemp()
        print(i, simulation._ambient_temp, simulation._house_temp)

    # redo the test but in the opposite direction. where the ambient is lower than the house and we have a lack of light
    simulation._ambient_temp = 10.0
    simulation._house_temp = 15.0
    print('cooling test in low ambient light')
    for i in range(50):
        simulation.updateAmbientTemp()
        print(i, simulation._ambient_temp, simulation._house_temp)

    # redo the test this time but add in a higher ambient light level. this should cause the greenhouse to heat above the
    # ambient temperature. however as the difference between the two increases it should produce more resistance to heating up
    # further as the ambient will try to cool the house. we will use 100,000 lumens here as this is the maximum lighting level
    # we will have in the simulation.
    simulation._ambient_temp = 15.0
    simulation._house_temp = 15.0
    simulation._ambient_light = 100000.0
    print('heating test in high ambient light')
    for i in range(300):
        simulation.updateAmbientTemp()
        print(i, simulation._ambient_temp, simulation._house_temp)

    # final test just to see how long the greenhouse will cool when the ambient light is removed
    simulation._ambient_light = 100.0
    print('cooling test with light removed')
    for i in range(300):
        simulation.updateAmbientTemp()
        print(i, simulation._ambient_temp, simulation._house_temp)

# test function to see if the humidity simulation parts are working correctly
def testHumidityLevels():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # first we will make sure that the relative humidity calculations are working correctly
    print(simulation.calculateRelativeHumidity(5.5, 5.0))
    print(simulation.calculateRelativeHumidity(10.25, 5.0))
    print(simulation.calculateRelativeHumidity(15.75, 5.0))
    print(simulation.calculateRelativeHumidity(20.23, 10.0))

    # start with a base temperature and humidity and increase the temperature and see how the relative humidity reacts
    # this is a basic test before all the other factors that can affect the humidity are added in.
    #simulation._house_temp = 10
    #simulation._house_air_moisture = 5.0
    #simulation._house_humidity = simulation.calculateRelativeHumidity(simulation._house_temp, simulation._house_air_moisture)
    #print('initial relative humidity', simulation._house_humidity)
    #for i in range(10):
    #    simulation._house_temp += 1
    #    simulation.updateHumidityValues()
    #    print(i, simulation._house_temp, simulation._house_humidity)

    # set the house temperature higher than the ambient with the same moisture content to see how long it takes to get the
    # humidity to equalise
    simulation._house_temp = 15.0
    simulation._ambient_temp = 10.0
    simulation._ambient_humidity = 80.0
    simulation._house_air_moisture = simulation.calculateAirMoisture(10.0, 80.0)
    simulation._house_humidity = simulation.calculateRelativeHumidity(15.0, simulation._house_air_moisture)
    print('house moisture equalisation time, low inside, high outside')
    for i in range(300):
        print(i, simulation._house_air_moisture, simulation.calculateAirMoisture(10.0, 80.0), simulation._house_humidity, simulation._ambient_humidity)
        simulation.updateHumidityValues()

    # set the house temp higher than the ambient but have the house humidity higher than ambient
    simulation._house_temp = 15.0
    simulation._ambient_temp = 10.0
    simulation._ambient_humidity = 50.0
    simulation._house_air_moisture = simulation.calculateAirMoisture(15.0, 80)
    simulation._house_humidity = 80.0
    print('house moisture equalisation time, high inside, low outside')
    for i in range(400):
        print(i, simulation._house_air_moisture, simulation.calculateAirMoisture(10.0, 50.0), simulation._house_humidity, simulation._ambient_humidity)
        simulation.updateHumidityValues()

    # check to see if the dehumidifier works
    simulation._house_temp = 15.0
    simulation._ambient_temp = 15.0
    simulation._ambient_humidity = 80.0
    simulation._house_air_moisture = simulation.calculateAirMoisture(15.0, 80)
    simulation._house_humidity = 80.0
    simulation._dehumidifier_state = True
    print('dehumidifier test')
    for i in range(100):
        print(i, simulation._house_air_moisture, simulation.calculateAirMoisture(15.0, 80), simulation._house_humidity, simulation._ambient_humidity)
        simulation.updateHumidityValues()

    # check to see if the evaporation trays work
    simulation._house_temp = 15.0
    simulation._ambient_temp = 15.0
    simulation._ambient_humidity = 50.0
    simulation._house_air_moisture = simulation.calculateAirMoisture(15.0, 50)
    simulation._house_humidity = 50.0
    simulation._dehumidifier_state = False
    simulation._water_evap_tray_current_litres = 0.5
    print('evaporation tray test')
    for i in range(30):
        print(i, simulation._house_air_moisture, simulation.calculateAirMoisture(15.0, 50), simulation._house_humidity, simulation._ambient_humidity, simulation._water_evap_tray_current_litres)
        simulation.updateHumidityValues()

# test function to see how the external fan is working at replacing air in the greenhouse
def testExternalFan():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # first test to see if the acutator function is actually working
    #print('acutator test')
    #print('state, speed', simulation._exhaust_fan_state, simulation._exhaust_fan_speed)
    #simulation.externalFanActuator(True, 10)
    #print('state, speed', simulation._exhaust_fan_state, simulation._exhaust_fan_speed)
    #simulation.externalFanActuator(True, 30)
    #print('state, speed', simulation._exhaust_fan_state, simulation._exhaust_fan_speed)
    #simulation.externalFanActuator(True, -5)
    #print('state, speed', simulation._exhaust_fan_state, simulation._exhaust_fan_speed)
    #simulation.externalFanActuator(False, 30)
    #print('state, speed', simulation._exhaust_fan_state, simulation._exhaust_fan_speed)

    # first test is to see if the logic is working where the house temp is higher than ambient
    print('house temp above ambient with fan')
    simulation._ambient_temp = 15.0
    simulation._house_temp = 25.0
    simulation._exhaust_fan_speed = 2000.0
    simulation._exhaust_fan_state = True
    for i in range(100):
        simulation.applyFanEffects()
        print(i, simulation._house_temp)

    # now test teh other direction to see how the house temp is below ambient
    print('house temp below ambient with fan')
    simulation._ambient_temp = 25.0
    simulation._house_temp = 15.0
    simulation._exhaust_fan_speed = 2000.0
    simulation._exhaust_fan_state = True
    for i in range(100):
        simulation.applyFanEffects()
        print(i, simulation._house_temp)

    # now test the humidity being higher than the ambient and how fast that reduces
    print('house humidty above ambient with fan')
    simulation._ambient_temp = 15.0
    simulation._house_temp = 15.0
    simulation._ambient_humidity = 50.0
    simulation._house_humidity = 80.0
    simulation._exhaust_fan_speed = 2000.0
    simulation._exhaust_fan_state = True
    for i in range(100):
        simulation.applyFanEffects()
        print(i, simulation._house_humidity, simulation._ambient_humidity)

    # now test the humidity being lower than ambient and how fast that increases
    print('house humidty below ambient with fan')
    simulation._ambient_temp = 15.0
    simulation._house_temp = 15.0
    simulation._ambient_humidity = 80.0
    simulation._house_humidity = 50.0
    simulation._exhaust_fan_speed = 2000.0
    simulation._exhaust_fan_state = True
    for i in range(100):
        simulation.applyFanEffects()
        print(i, simulation._house_humidity, simulation._ambient_humidity)

# function that will test how the heating element will work
def testHeatingAcutator():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # run a test where the ambient light is below 2000 units but we have the heater on
    simulation._ambient_temp = 10.0
    simulation._house_temp = 10.0
    simulation._ambient_light = 1500.0
    simulation._ambient_humidity = 80.0
    simulation._house_humidity = 80.0
    simulation._heater_state = True
    print('heating in low light')
    for i in range(200):
        simulation.updateAmbientTemp()
        print(i, simulation._house_temp, simulation._ambient_temp)

    # run a test where the ambient light is similar to that of a clear transition day
    simulation._ambient_temp = 10.0
    simulation._house_temp = 10.0
    simulation._ambient_light = 50000.0
    simulation._ambient_humidity = 80.0
    simulation._house_humidity = 80.0
    simulation._heater_state = True
    print('heating in transition day max light')
    for i in range(300):
        simulation.updateAmbientTemp()
        print(i, simulation._house_temp, simulation._ambient_temp)

    # run a test where the ambient light is similar to that of a clear summer day
    simulation._ambient_temp = 10.0
    simulation._house_temp = 10.0
    simulation._ambient_light = 100000.0
    simulation._ambient_humidity = 80.0
    simulation._house_humidity = 80.0
    simulation._heater_state = True
    print('heating in summer day max light')
    for i in range(300):
        simulation.updateAmbientTemp()
        print(i, simulation._house_temp, simulation._ambient_temp)

# function that will test the simulation of plant life within the greenhouse.
def testPlantSimulation():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # first get a single plant and test that the growth scores updates are working as they should
    simulation._house_temp = 15.0
    simulation._house_humidity = 75.0
    simulation._ambient_light = 2000.0
    simulation._soil_humidity = 80.0
    print('plant growth score testing')
    plant = PlantA()
    plant.updateGrowthScore(simulation._house_humidity, simulation._house_temp, simulation._soil_humidity, simulation._ambient_light)
    print(simulation._house_humidity, simulation._house_temp, simulation._soil_humidity, simulation._ambient_light, plant._growth_score, plant._light_time_last_24_hours)

    print('drop the lighting temporarily and it should reduce the total time')
    simulation._ambient_light = 100.0
    plant.updateGrowthScore(simulation._house_humidity, simulation._house_temp, simulation._soil_humidity, simulation._ambient_light)
    print(simulation._house_humidity, simulation._house_temp, simulation._soil_humidity, simulation._ambient_light, plant._growth_score, plant._light_time_last_24_hours)

    print('put everything out bar the lights and it should reduce the score by three')
    simulation._house_temp = 5.0
    simulation._house_humidity = 100.0
    simulation._soil_humidity = 20.0
    plant.updateGrowthScore(simulation._house_humidity, simulation._house_temp, simulation._soil_humidity, simulation._ambient_light)
    print(simulation._house_humidity, simulation._house_temp, simulation._soil_humidity, simulation._ambient_light, plant._growth_score, plant._light_time_last_24_hours)

    # we will add in two plants to the simulation to test the group update and evaporation into the air from the soil
    print('multi plant test with soil and air moisture levels')
    simulation._house_temp = 10.0
    simulation._house_humidity = 80.0
    simulation._house_air_moisture = simulation.calculateAirMoisture(simulation._house_temp, simulation._house_humidity)
    simulation._soil_humidity = simulation._water_soil_current_litres * 100.0 / simulation._water_soil_maximum_litres
    simulation._plants.append(PlantA())
    simulation._plants.append(PlantA())
    print('before updates', simulation._house_humidity, simulation._soil_humidity)
    for i in range(10):
        simulation.updateGrowthScores()
        print(i, simulation._house_humidity, simulation._soil_humidity)

    # we will see if the growth scores increase if we have everything in the right range
    print('simple plant test increase in growth score')
    simulation._house_temp = 20.0
    simulation._house_humidity = 80.0
    simulation._water_soil_current_litres = 0.8 * simulation._water_soil_maximum_litres;
    simulation._house_air_moisture = simulation.calculateAirMoisture(simulation._house_temp, simulation._house_humidity)
    simulation._soil_humidity = simulation._water_soil_current_litres * 100.0 / simulation._water_soil_maximum_litres
    simulation._plants.clear()
    simulation._plants.append(PlantA())
    for i in range(10):
        simulation.updateGrowthScores()
        print(i, simulation._plants[0]._growth_score)


# test function to see if the cloud cover stuff is working
def testCloudCoverage():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # see how the cloud coverage function works on each step. Note this is governed by randomness so the results
    # will be different each pass
    for i in range(300):
        print(i, simulation._cloud_cover, simulation._cloud_steps, simulation._cloud_change, simulation._cloud_change / 60)
        simulation.updateCloudCover()

# bug test to see if the ambient light level drops to negative
def bugTestSimulation2Weeks():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # bug appears randon in nature so will see if it is seasonal
    # simulation was crashing as a negative air temperature produced a negative index for the air moisture
    # the cheap hackish solution is to clamp it to 0 if the temp goes negative
    simulation._random_choice = 0

    # run this for 30000 ticks and see what happens
    for j in range(100):
        for i in range(30000):
            simulation.tick()

# bug test to see if the ambient light can show a negative value
def bugTestAmbientLight():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # pick a season for testing purposes and produce two arrays for catching values to be plotted on a graph
    simulation._random_choice = 0
    y_axis = []

    # run this for 1440 ticks just to see what happens in terms of ambient light values
    for i in range(1440):
        simulation.tick()
        y_axis.append(simulation.ambientLightSensor())
    plotProfile(y_axis, 'Ambient Light Check', 'Light (lux)')

# bug test to see if the ambient and house humidity goes off the scale with using the fan
def bugTestHumidityExternalFan():
    # get a simulation object for testing purposes
    simulation = RaspberryPiSimulation()

    # pick a season for testing purposes
    simulation._random_choice = 0

    # run this for a number of ticks with the fan on and see what happens with the house and ambient humidities
    simulation.tick()
    simulation.externalFanActuator(True, 5)
    simulation._house_humidity = 100
    simulation._house_air_moisture = simulation.calculateAirMoisture(simulation._house_temp, simulation._house_humidity)
    for i in range(200):
        simulation.tick()
        print('i, ambient humidity, house humidity', i, simulation.ambientHumiditySensor(), simulation.houseHumiditySensor())

# only execute the testing code if this script is run directly
if __name__ == '__main__':
    #test_profiles = ExternalVariableProfiles()
    #test = RaspberryPiSimulation()
    #test.tick()

    # run the test functionality to verify that things are working ok
    #testWaterLevels()
    #testAmbientTemps()
    #testHumidityLevels()
    testExternalFan()
    #testHeatingAcutator()
    #testPlantSimulation()
    #testCloudCoverage()

    # bug testing work
    #bugTestSimulation2Weeks()
    #bugTestAmbientLight()
    #bugTestHumidityExternalFan()

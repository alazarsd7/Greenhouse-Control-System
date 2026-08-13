"""
gui_v2.py

Graphical User Interface for the Greenhouse Control System.

This module is responsible for creating and managing the graphical user interface (GUI) for the 
greenhouse simulation.
It displays live environmental conditions, actuator states,performance graphs, historical statistics, 
system logs and allows us as users to configure greenhouse settings and plant profiles through an interactive 
interface.

"""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGridLayout,
    QLabel,
    QTableWidgetItem,
    QGroupBox,
    QTabWidget,
    QTableWidget,
    QPushButton,
    QSpinBox,
    QComboBox,
    QFormLayout
)
from PyQt6.QtCore import QTimer
from graphs import LiveGraph
import csv
from collections import deque
from PyQt6.QtGui import QFont
from theme import DARK_THEME
import json
import os


     # The file below will be representing the main graphical user interface of the greenhouse 
     # control system.
     # It also manages the application's dashboard graphs, statistics logs and settings pages.
     # while it also continuously displaying live data from the greenhouse simulation. 

class GreenhouseGUI(QWidget):


    # Here we are  initializing  the Graphical user intrface

    # The constructor here creates the main application window , it stores a reference to the 
    # greenhouse system, it initialises statistical variables. 
    # it applies the application theme , builds the user interface and also starts a timer 
    # that refreshes the display every second. 


    def __init__(self, system):
        super().__init__()
       

    # This stores a reference to the greenhouse simulation so that the GUI can retrieve live
    # sensor readings, controller information and plant data.

        self.system = system

        # Creates lists that store historical sensor readings collected during the simulation. 
        # These values are later used to calculate statistics such as maximum, minimum and average readings.

        self.temperature_history = []
        self.humidity_history = []
        self.soil_history = []
        self.growth_history = []

        self.heater_count = 0
        self.fan_count = 0
        self.light_count = 0
        self.soil_pump_count = 0

        self.last_heater = "OFF"
        self.last_fan = "OFF"
        self.last_light = "OFF"
        self.last_soil = "OFF"

        self.setWindowTitle("🌿 Greenhouse Control System")
        self.resize(1500, 900)

        self.setStyleSheet(DARK_THEME)

        self.build_ui()
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_ui)
        self.timer.start(1000)

    

    def update_history(self, sensors, plant):

        self.temperature_history.append(sensors["house_temp"])
        self.humidity_history.append(sensors["house_humidity"])
        self.soil_history.append(sensors["soil_humidity"])
        self.growth_history.append(plant["Growth Score"])


        
        # Update Actuator Activation Counters
        
        # This method monitors the operating state of each actuator and records every new activation. 
        # By comparing the previous and current actuator states, the system avoids counting the same
        # activation multiple times while the actuator remains switched on.
        
    def update_actuator_counts(self, controller):

        # Detect when the heater changes from OFF to ON.
        # A new activation is counted only when the state changes, preventing duplicate counts 
        # while the heater remains active.

        if controller.heater == "ON" and self.last_heater == "OFF":
            self.heater_count += 1
        self.last_heater = controller.heater

       # Detects a new fan activation by comparing its current operating state with its previous state.

        if controller.fan == "ON" and self.last_fan == "OFF":
            self.fan_count += 1
        self.last_fan = controller.fan

        # Records each new grow light activation so that lighting activity can be included in the
        # simulation statistics.

        if controller.lights == "ON" and self.last_light == "OFF":
            self.light_count += 1
        self.last_light = controller.lights

        
      # Record each activation of the soil irrigation pump whenever it begins supplying water to the
      # greenhouse.

        if controller.soil_pump == "ON" and self.last_soil == "OFF":
            self.soil_pump_count += 1
        self.last_soil = controller.soil_pump


    
        # Update Dashboard Information
        
        # This method refreshes all information displayed on the dashboard using the latest sensor
        # readings, controller states and plant data. It also ensures that users always see the current
        # environmental conditions and operating status of the greenhouse system.
    
    def update_dashboard(self, sensors, controller, plant):

        # Update the indoor environmental conditions shown on the dashboard using the latest sensor
        # readings collected from the greenhouse.

        self.house_temp.setText(
            f"🌡 Temperature : {sensors['house_temp']:.2f} °C"
        )

        self.house_humidity.setText(
            f"💧 Humidity : {sensors['house_humidity']:.2f} %"
        )

        self.house_soil.setText(
            f"🌱 Soil Moisture : {sensors['soil_humidity']:.2f} %"
        )

        # Displays the latest outdoor environmental conditions so that us as users can compare external
        # weather with the greenhouse environment.

        self.outside_temp.setText(
            f"🌡 Temperature : {sensors['ambient_temp']:.2f} °C"
        )

        self.outside_humidity.setText(
            f"💧 Humidity : {sensors['ambient_humidity']:.2f} %"
        )

        self.outside_light.setText(
            f"☀ Light : {sensors['ambient_light']:.2f} lux"
        )

        self.growth_score.setText(
            f"🌱 Growth Score : {plant['Growth Score']}"
        )

        self.current_plant.setText(
            f"🌱 Plant : {self.plant_selector.currentText()}"
        )
         
        # Determine the current health status of the plant by evaluating its growth score. A descriptive
        # status message is displayed to help users quickly assess overall plant condition.

        growth = plant["Growth Score"]

        if growth >= 950:
            status = "🌿 Excellent - Ideal Conditions"

        elif growth >= 850:
            status = "✅ Healthy - Growing Well"

        elif growth >= 700:
            status = "⚠ Needs Attention - Check Environment"

        elif growth >= 500:
            status = "🟠 Poor - Growth Slowing"

        else:
            status = "🔴 Critical - Immediate Action Required"


        self.plant_status.setText(f"Status : {status}")

        # Displays the current operating state of each actuator so that users can monitor which devices
        # are actively controlling the greenhouse.


        self.heater.setText(
            f"🟢 Heater : {controller.heater}"
        )

        self.fan.setText(
            f"🔵 Fan : {controller.fan}"
        )

        self.lights.setText(
            f"💡 Lights : {controller.lights}"
        )

        self.soil_pump.setText(
            f"🚿 Soil Pump : {controller.soil_pump}"
        )

        self.humidity_pump.setText(
            f"💧 Humidity Pump : {controller.evap_pump}"
        )

        self.dehumidifier.setText(
            f"⬜ Dehumidifier : {controller.dehumidifier}"
        )

        
        # Update Live Graphs
        
        # This method refreshes each live graph using the most recent environmental readings and plant
        # growth score. The graphs provide a visual representation of how the greenhouse conditions
        # change over time during the simulation.
        
    def update_graphs(self, sensors, plant):

    
      # Refreshws  each graph with the latest sensor data so that users can monitor changes in the
      # greenhouse environment in real time.


        self.temperature_graph.update_graph(
            sensors["house_temp"]
        )

        self.humidity_graph.update_graph(
            sensors["house_humidity"]
        )

        self.soil_graph.update_graph(
            sensors["soil_humidity"]
        )

        self.growth_graph.update_graph(
            plant["Growth Score"]
        )
         
    
    # Update Statistics
    
    # This method calculates statistical information from the historical sensor readings collected
    # during the simulation. The calculated values are displayed on the Statistics page to provide a
    # summary of the greenhouse's overall performance.
    

    def update_statistics(self):

        # Calculates and display the highest, lowest and average environmental readings recorded since
        # the simulation has started.

        self.max_temp_label.setText(
            f"Highest Temperature : {max(self.temperature_history):.2f} °C"
        )
        self.min_temp_label.setText(
            f"Lowest Temperature : {min(self.temperature_history):.2f} °C"
        )

        self.avg_temp_label.setText(
            f"Average Temperature : {sum(self.temperature_history)/len(self.temperature_history):.2f} °C"
        )

        self.avg_humidity_label.setText(
            f"Average Humidity : {sum(self.humidity_history)/len(self.humidity_history):.2f} %"
        )

        self.avg_soil_label.setText(
            f"Average Soil Moisture : {sum(self.soil_history)/len(self.soil_history):.2f} %"
        )

        self.max_growth_label.setText(
            f"Highest Growth Score : {max(self.growth_history)}"
        )

        # Displays the total number of actuator activations that have occurred during the simulation. 
        # These values help users analyse how frequently the control system has responded to 
        # environmental changes.

        self.heater_count_label.setText(
            f"Heater Activations : {self.heater_count}"
        )

        self.fan_count_label.setText(
            f"Fan Activations : {self.fan_count}"
        )

        self.light_count_label.setText(
            f"Lights Activations : {self.light_count}"
        )

        self.soil_count_label.setText(
            f"Soil Pump Activations : {self.soil_pump_count}"
        )



    # Refresh System Logs
        
    # This method updates the Logs page by loading the latest entries from the greenhouse log file. 
    # It ensures that newly recorded sensor readings and actuator states are available for review.
    
    def update_logs(self):

        # Reloads the latest log entries from the CSV file so that the Logs page always displays 
        # the most recent simulation activity.

        self.load_logs()

      
    # Build the User Interface
        
    # This method creates and organises all pages,layouts and widgets that make up the graphical
    # user interface. It initialises the dashboard, graphs, statistics, logs and settings pages
    # before adding them to the main application window.
     
    def build_ui(self):

        # Creates the main layout that will contain the application's tab widget and organise 
        #the entire graphical interface.

        self.main_layout = QVBoxLayout()

        self.tabs = QTabWidget()

        # Creates the individual pages that will be shown within the tab widget. Each page represents a
        # different feature of the greenhouse application.

        self.dashboard_page = QWidget()
        self.graphs_page = QWidget()
        self.graphs_layout = QGridLayout()
        self.graphs_page.setLayout(self.graphs_layout)
        self.statistics_page = QWidget()
        self.statistics_layout = QVBoxLayout()

        self.statistics_page.setLayout(self.statistics_layout)
        self.logs_page = QWidget()
        self.logs_layout = QVBoxLayout()

        self.logs_page.setLayout(self.logs_layout)
        self.settings_page = QWidget()
        self.settings_layout = QVBoxLayout()

        self.settings_page.setLayout(self.settings_layout)

        # Creates the settings section that allows users to select a plant profile. Each profile loads a
        # predefined set of environmental requirements suitable for that particular plant.

        plant_group = QGroupBox("🌱 Plant Profile")

        plant_layout = QFormLayout()

        self.plant_selector = QComboBox()

        self.plant_selector.addItems([
            "Plant A",
            "Plant B",
            "Plant C"
        ])

        # Makes the combo box wider for the dropdown to be visibe to the users. 
        self.plant_selector.setMinimumWidth(220)

        self.plant_selector.currentTextChanged.connect(self.load_plant_profile)

        plant_layout.addRow("Select Plant", self.plant_selector)

        plant_group.setLayout(plant_layout)

        self.settings_layout.addWidget(plant_group)

       
        # Creates controls that allow users to configure the minimum and maximum temperature 
        # thresholds used by the greenhouse controller.

        temp_group = QGroupBox("🌡 Temperature Settings")

        temp_layout = QFormLayout()

        self.min_temp = QSpinBox()
        self.max_temp = QSpinBox()

        self.min_temp.setRange(-20, 50)
        self.max_temp.setRange(-20, 50)

        self.min_temp.setValue(18)
        self.max_temp.setValue(26)

        temp_layout.addRow("Minimum Temperature", self.min_temp)
        temp_layout.addRow("Maximum Temperature", self.max_temp)

        temp_group.setLayout(temp_layout)
        self.settings_layout.addWidget(temp_group)

        # Create controls that allow users to adjust the acceptable humidity range for the selected 
        # plant profile. 

        humidity_group = QGroupBox("💧 Humidity Settings")

        humidity_layout = QFormLayout()

        self.min_humidity = QSpinBox()
        self.max_humidity = QSpinBox()

        self.min_humidity.setRange(0, 100)
        self.max_humidity.setRange(0, 100)

        self.min_humidity.setValue(45)
        self.max_humidity.setValue(75)

        humidity_layout.addRow("Minimum Humidity", self.min_humidity)
        humidity_layout.addRow("Maximum Humidity", self.max_humidity)

        humidity_group.setLayout(humidity_layout)

        self.settings_layout.addWidget(humidity_group)

        # Creates controls that define the minimum soil moisture level required before 
        #irrigation is activated.

        soil_group = QGroupBox("🌱 Soil Moisture")

        soil_layout = QFormLayout()

        self.min_soil = QSpinBox()

        self.min_soil.setRange(0, 100)
        self.min_soil.setValue(50)

        soil_layout.addRow("Minimum Soil Moisture", self.min_soil)

        soil_group.setLayout(soil_layout)

        self.settings_layout.addWidget(soil_group)
        
        # Create controls that specify the minimum ambient light level required before the grow 
        # lights are switched on automatically.

        light_group = QGroupBox("☀ Lighting")

        light_layout = QFormLayout()

        self.min_light = QSpinBox()

        self.min_light.setRange(0, 100000)
        self.min_light.setValue(250)

        light_layout.addRow("Minimum Light", self.min_light)

        light_group.setLayout(light_layout)

        self.settings_layout.addWidget(light_group)

        self.save_button = QPushButton("💾 Save Settings")

        self.settings_layout.addWidget(self.save_button)

        self.save_button.clicked.connect(self.save_settings)
        
        # Create a table that displays historical sensor readings and actuator activity recorded during
        # the simulation. The information is loaded from the greenhouse log file whenever the Logs page
        # is opened.

        self.logs_table = QTableWidget()

        self.logs_table.setColumnCount(7)

        self.logs_table.setHorizontalHeaderLabels([
            "Time",
            "Temperature",
            "Humidity",
            "Soil",
            "Heater",
            "Fan",
            "Lights"
        ])

        self.logs_layout.addWidget(self.logs_table)

       # Create labels that will display calculated statistics based on the historical sensor data
       # collected throughout the simulation.

        self.max_temp_label = QLabel("Highest Temperature : --")
        self.min_temp_label = QLabel("Lowest Temperature : --")
        self.avg_temp_label = QLabel("Average Temperature : --")

        self.avg_humidity_label = QLabel("Average Humidity : --")

        self.avg_soil_label = QLabel("Average Soil Moisture : --")

        self.max_growth_label = QLabel("Highest Growth Score : --")

        self.heater_count_label = QLabel("Heater Activations : 0")
        self.fan_count_label = QLabel("Fan Activations : 0")
        self.light_count_label = QLabel("Lights Activations : 0")
        self.soil_count_label = QLabel("Soil Pump Activations : 0")

        # Applys a consistent font style to the statistics page so that important information is clearly
        # highlighted and easy for users to read.


        stats_font = QFont("Segoe UI", 12)
        stats_font.setBold(True)

        self.max_temp_label.setFont(stats_font)
        self.min_temp_label.setFont(stats_font)
        self.avg_temp_label.setFont(stats_font)

        self.avg_humidity_label.setFont(stats_font)
        self.avg_soil_label.setFont(stats_font)

        self.max_growth_label.setFont(stats_font)

        self.heater_count_label.setFont(stats_font)
        self.fan_count_label.setFont(stats_font)
        self.light_count_label.setFont(stats_font)
        self.soil_count_label.setFont(stats_font)

       # Creates a grid layout that organises the statistical information into separate cards.
       # Each card focuses on a different aspect of the greenhouse system for improved readability.
        
        stats_grid = QGridLayout()
        stats_grid.setHorizontalSpacing(20)
        stats_grid.setVerticalSpacing(20)


        # Creates a section that summarises temperature statistics recorded during the simulation,
        # including the highest, lowest and average temperature values.


        temp_group = QGroupBox("🌡 Temperature")

        temp_layout = QVBoxLayout()

        temp_layout.addWidget(self.max_temp_label)
        temp_layout.addWidget(self.min_temp_label)
        temp_layout.addWidget(self.avg_temp_label)

        temp_group.setLayout(temp_layout)

        # Creates a section that displays humidity and soil moisture statistics collected throughout
        # the greenhouse simulation.

        env_group = QGroupBox("💧 Environment")

        env_layout = QVBoxLayout()

        env_layout.addWidget(self.avg_humidity_label)
        env_layout.addWidget(self.avg_soil_label)

        env_group.setLayout(env_layout)

        # Creates a section that displays information about plant performance, including the highest
        # growth score achieved during the simulation.

        plant_group = QGroupBox("🌱 Plant")

        plant_layout = QVBoxLayout()

        plant_layout.addWidget(self.max_growth_label)

        plant_group.setLayout(plant_layout)

        # Creates a section that summarises how frequently each actuator has operated during the simulation.
        # These values help evaluate controller activity over time.

        actuator_group = QGroupBox("⚙ Actuators")

        actuator_layout = QVBoxLayout()

        actuator_layout.addWidget(self.heater_count_label)
        actuator_layout.addWidget(self.fan_count_label)
        actuator_layout.addWidget(self.light_count_label)
        actuator_layout.addWidget(self.soil_count_label)

        actuator_group.setLayout(actuator_layout)

        # Adds cards to grid

        stats_grid.addWidget(temp_group, 0, 0)
        stats_grid.addWidget(env_group, 0, 1)
        stats_grid.addWidget(plant_group, 1, 0)
        stats_grid.addWidget(actuator_group, 1, 1)

        self.statistics_layout.addLayout(stats_grid)
        self.statistics_layout.addStretch()

        # Create live graphs that continuously display changes in environmental conditions and plant
        # growth throughout the simulation.

        self.temperature_graph = LiveGraph(
            "House Temperature (°C)",
            "#ff5555"
        )

        self.humidity_graph = LiveGraph(
            "House Humidity (%)",
            "#4fc3f7"
        )

        self.soil_graph = LiveGraph(
            "Soil Moisture (%)",
            "#81c784"
        )

        self.growth_graph = LiveGraph(
            "Plant Growth Score",
            "#ffd54f"
        )

        # Retrieves the current controller settings and apply the configured environmental thresholds
        # to the live graphs so users can easily compare real-time readings against their target ranges.

        controller = self.system.get_controller()

        self.temperature_graph.set_thresholds(
            controller.min_temp,
            controller.max_temp
        )

        self.humidity_graph.set_thresholds(
            controller.min_humidity,
            controller.max_humidity
        )

        self.soil_graph.set_thresholds(
            controller.min_soil_humidity
        )

        self.graphs_layout.addWidget(self.temperature_graph, 0, 0)

        self.graphs_layout.addWidget(self.humidity_graph, 0, 1)

        self.graphs_layout.addWidget(self.growth_graph, 1, 0)

        self.graphs_layout.addWidget(self.soil_graph, 1, 1)

        # Adds each page to the application's tab widget, allowing users to navigate between the dashboard,
        # graphs, statistics, logs and settings sections.

        self.tabs.addTab(self.dashboard_page, "🏠 Dashboard")
        self.tabs.addTab(self.graphs_page, "📈 Graphs")
        self.tabs.addTab(self.statistics_page, "📊 Statistics")
        self.tabs.addTab(self.logs_page, "📄 Logs")
        self.tabs.addTab(self.settings_page, "⚙ Settings")

        self.tabs.currentChanged.connect(self.tab_changed)

        # Completes the construction of the graphical user interface by adding the tab widget to the main
        # layout, building the dashboard, loading any previously saved settings and displaying the
        # finished interface.

        self.main_layout.addWidget(self.tabs)
        self.build_dashboard()
        self.load_settings()
        self.setLayout(self.main_layout)

     
     # Build Dashboard
        
    # This method creates the main dashboard displayed when the application starts. The dashboard is
    # organised into separate sections that present indoor conditions, outdoor conditions, plant
    # information, actuator status and water tank information in a clear and user-friendly layout.

    def build_dashboard(self):

        # Create the main grid layout used to organise all dashboard components. 
        # Each section of the dashboard occupies a dedicated position within
        # the grid to improve readability.

        layout = QGridLayout()

        self.dashboard_page.setLayout(layout)

        # Creates a section that displays the current environmental conditions outside the greenhouse.
        # These values allow users to compare external weather with the controlled greenhouse environment.

        self.outside_box = QGroupBox("🌍 Outside Conditions")
        outside_layout = QVBoxLayout()

        # Creates labels that will display the latest outdoor temperature, humidity and ambient light
        # readings received from the greenhouse simulation.

        self.outside_temp = QLabel("🌡 Temperature : -- °C")
        self.outside_humidity = QLabel("💧 Humidity : -- %")
        self.outside_light = QLabel("☀ Light : -- lux")

        # Adds them to the layout
        outside_layout.addWidget(self.outside_temp)
        outside_layout.addWidget(self.outside_humidity)
        outside_layout.addWidget(self.outside_light)

        # Puts the layout inside the group box
        self.outside_box.setLayout(outside_layout)

        # Adds the group box to the dashboard grid
        layout.addWidget(self.outside_box, 0, 1)


        # Creates a section that displays the current environmental conditions inside the greenhouse.
        # These values allow us as users to monitor whether the controller is maintaining suitable conditions.

        self.house_box = QGroupBox("🏠 House Conditions")
        house_layout = QVBoxLayout()

        # Creates labels that display the latest indoor temperature, humidity and soil moisture values
        # collected from the greenhouse sensors.

        self.house_temp = QLabel("🌡 Temperature : -- °C")

        self.house_humidity = QLabel("💧 Humidity : -- %")

        self.house_soil = QLabel("🌱 Soil Moisture : -- %")

        house_layout.addWidget(self.house_temp)

        house_layout.addWidget(self.house_humidity)

        house_layout.addWidget(self.house_soil)

        self.house_box.setLayout(house_layout)

        layout.addWidget(self.house_box, 0, 0)

        # Creates a section that presents information about the selected plant, including its current growth
        # score and overall health status.

        self.plant_box = QGroupBox("🌱 Plant")

        plant_layout = QVBoxLayout()

        self.growth_score = QLabel("🌱 Growth Score : --")

        self.current_plant = QLabel("Plant : Plant A")

        plant_layout.addWidget(self.current_plant)

        self.plant_status = QLabel("Status : --")


        plant_layout.addWidget(self.growth_score)

        plant_layout.addWidget(self.plant_status)
        

        self.plant_box.setLayout(plant_layout)
        
        # Creates a section that displays the operating status of each greenhouse actuator. 
        # This allows users to monitor which control devices are currently active.

        self.actuator_box = QGroupBox("⚙ Actuators")

        actuator_layout = QVBoxLayout()

        self.heater = QLabel("🟢 Heater : OFF")

        self.fan = QLabel("🔵 Fan : OFF")

        self.lights = QLabel("💡 Lights : OFF")

        self.soil_pump = QLabel("🚿 Soil Pump : OFF")

        self.humidity_pump = QLabel("💧 Humidity Pump : OFF")

        self.dehumidifier = QLabel("⬜ Dehumidifier : OFF")

        actuator_layout.addWidget(self.heater)

        actuator_layout.addWidget(self.fan)

        actuator_layout.addWidget(self.lights)

        actuator_layout.addWidget(self.soil_pump)

        actuator_layout.addWidget(self.humidity_pump)

        actuator_layout.addWidget(self.dehumidifier)

        self.actuator_box.setLayout(actuator_layout)


        layout.addWidget(self.plant_box, 1, 0)

        layout.addWidget(self.actuator_box, 1, 1)

    # Update User Interface
        
    # This method is executed periodically by the GUI timer to refresh the entire application. 
    # It updates the greenhouse simulation, retrieves thelatest sensor readings, refreshes the 
    #dashboard,updates the graphs, recalculates statistics and records actuator activity.
     
    def update_ui(self):

        # Advances the greenhouse simulation by one update cycle before retrieving the latest sensor 
        # and controller information.

        self.system.update()

        # Retrieves the latest information generated by the simulation. These values are used to refresh 
        # all sections of the graphical user interface.

        sensors = self.system.get_sensor_data()
        controller = self.system.get_controller()
        plant = self.system.get_plants()[0]

        # Refreshes every section of the application using the latest simulation data so that the interface
        # remains synchronised with the greenhouse system.

        self.update_history(sensors, plant)
        self.update_actuator_counts(controller)
        self.update_graphs(sensors, plant)
        self.update_statistics()
        self.update_dashboard(sensors, controller, plant)

    # Handle Tab Changes
        
    # This method is called whenever the user switches between application tabs. It performs any
    # updates required for the selected page, such as refreshing the system logs when the Logs 
    # page is opened.
   

    def tab_changed(self, index):

        # Reload the log file whenever the Logs page is opened to ensure the most recent simulation
        # activity is displayed.

        if self.tabs.tabText(index) == "📄 Logs":
            self.load_logs()
        
    # Load System Logs
        
    # This method reads the greenhouse log file and displays its contents within the Logs page. 
    # Each entry contains historical sensor readings and actuator states recorded during the simulation.
    
    def load_logs(self):

        try:
            with open("greenhouse_log.csv", "r") as file:
                reader = csv.reader(file)
                header = next(reader, None)
                data = deque(reader, maxlen=100)

            self.logs_table.clearContents()
            self.logs_table.setRowCount(len(data))

            # Maps table columns to the correct CSV column indices:
            # Tick, House Temp, House Humidity, Soil Humidity, Heater, Fan, Lights.

            desired_indices = [0, 1, 2, 3, 7, 8, 9]

            for row_index, row in enumerate(data):
                for col_index, csv_index in enumerate(desired_indices):
                    if csv_index < len(row):
                        self.logs_table.setItem(
                            row_index,
                            col_index,
                            QTableWidgetItem(row[csv_index])
                        )

        except FileNotFoundError:
            pass

        
    # Save User Settings
            
    # This method stores the current greenhouse configuration and selected plant profile in a
    # JSON file. Saving these values allows the application to restore the user's preferences
    # when it is started again.
       
    def save_settings(self):         

        controller = self.system.get_controller()

        controller.min_temp = self.min_temp.value()
        controller.max_temp = self.max_temp.value()

        controller.min_humidity = self.min_humidity.value()
        controller.max_humidity = self.max_humidity.value()

        controller.min_soil_humidity = self.min_soil.value()

        controller.min_light = self.min_light.value()

        selected = self.plant_selector.currentText()

        self.system.set_plant(selected)

        # Collects the current configuration values before writing them to the settings file for future sessions.

        settings = {
            "plant": selected,
            "min_temp": controller.min_temp,
            "max_temp": controller.max_temp,
            "min_humidity": controller.min_humidity,
            "max_humidity": controller.max_humidity,
            "min_soil": controller.min_soil_humidity,
            "min_light": controller.min_light
        }

        # Saves the configuration as a JSON file so that it can be automatically restored the next time the
        # application is launched.


        with open("settings.json", "w") as file:
            json.dump(settings, file, indent=4)
        

        # Update graph threshold lines
        self.temperature_graph.set_thresholds(
            controller.min_temp,
            controller.max_temp
        )

        self.humidity_graph.set_thresholds(
            controller.min_humidity,
            controller.max_humidity
        )

        self.soil_graph.set_thresholds(
            controller.min_soil_humidity
        )


      
    # Load Plant Profile
        
    # This method updates the greenhouse controller with the environmental requirements of the
    # selected plant profile. Each predefined profile applies a different set of threshold values that
    # are appropriate for the selected plant.
   
    def load_plant_profile(self, plant):

        if plant == "Plant A":

            self.min_temp.setValue(10)
            self.max_temp.setValue(25)

            self.min_humidity.setValue(50)
            self.max_humidity.setValue(95)

            self.min_soil.setValue(50)

            self.min_light.setValue(1600)

        elif plant == "Plant B":

            self.min_temp.setValue(15)
            self.max_temp.setValue(30)

            self.min_humidity.setValue(30)
            self.max_humidity.setValue(80)

            self.min_soil.setValue(40)

            self.min_light.setValue(1600)

        elif plant == "Plant C":

            self.min_temp.setValue(18)
            self.max_temp.setValue(35)

            self.min_humidity.setValue(15)
            self.max_humidity.setValue(65)

            self.min_soil.setValue(30)

            self.min_light.setValue(1600)

    # Load Saved Settings
            
    # This method restores the previously saved greenhouse configuration from the settings file.
    # The saved values are applied to both the user interface and the greenhouse controller so that
    # the application resumes with the user's previous configuration.
        

    def load_settings(self):
        
        # Verify that a saved configuration file exists before attempting to restore any user settings.

        if not os.path.exists("settings.json"):
            return

        # Read the saved configuration from the JSON file so that the previous greenhouse settings can be
        # restored.

        with open("settings.json", "r") as file:
            settings = json.load(file)

        # Restores the saved values to the settings page so that the graphical interface reflects the stored
        # greenhouse configuration.

        self.plant_selector.setCurrentText(settings["plant"])

        self.min_temp.setValue(settings["min_temp"])
        self.max_temp.setValue(settings["max_temp"])

        self.min_humidity.setValue(settings["min_humidity"])
        self.max_humidity.setValue(settings["max_humidity"])

        self.min_soil.setValue(settings["min_soil"])

        self.min_light.setValue(settings["min_light"])

        controller = self.system.get_controller()

        controller.min_temp = settings["min_temp"]
        controller.max_temp = settings["max_temp"]

        controller.min_humidity = settings["min_humidity"]
        controller.max_humidity = settings["max_humidity"]

        controller.min_soil_humidity = settings["min_soil"]

        controller.min_light = settings["min_light"]
        
       # Restore the previously selected plant profile within the greenhouse simulation.

        self.system.set_plant(settings["plant"])

        # Refreshes the threshold indicators displayed on the live graphs so they remain consistent with
        # the restored controller configuration.

        self.temperature_graph.set_thresholds(
            controller.min_temp,
            controller.max_temp
        )

        self.humidity_graph.set_thresholds(
            controller.min_humidity,
            controller.max_humidity
        )

        self.soil_graph.set_thresholds(
            controller.min_soil_humidity
        )
        
       

            
                
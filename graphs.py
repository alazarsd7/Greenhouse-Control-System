"""
graphs.py

Live Graph Module

This module contains the LiveGraph class, which provides a reusable real-time graph widget for
displaying environmental sensor readings and plant growth data within the greenhouse application. 
Each graph automatically updates during the simulation and supports configurable
threshold indicators for monitoring target conditions.

"""

from collections import deque

import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import Qt


# LiveGraph Class

# This class creates a reusable live graph widget for displaying continuously changing environmental data. 
# Each graph maintains a rolling history of recent values and can display configurable threshold indicators 
# to assist with monitoring greenhouse conditions.

class LiveGraph(QWidget):


    # Initialise Live Graph
    
    # This constructor creates a graph widget with the required appearance, data storage and plotting configuration. 
    # The graph is prepared to display real-time environmental readings throughout the simulation.

    def __init__(self, title, colour):

        super().__init__()

        self.setMinimumHeight(220)

        # Stores the most recent graph values using a fixed-size queue. Limiting the history improves
        # performance while providing enough data for meaningful visualisation.

        self.data = deque(maxlen=100)

        # Configure the graph appearance to provide a clear and consistent visual presentation within
        # the greenhouse dashboard.

        self.graph = pg.PlotWidget()

        self.graph.setBackground("#2b2b2b")

        self.graph.setTitle(title, color="w", size="12pt")

        self.graph.showGrid(x=True, y=True)

        self.graph.setLabel("left", title)

        self.graph.setLabel("bottom", "Time")

        pen = pg.mkPen(color=colour, width=3)

        self.line = self.graph.plot([], [], pen=pen)

        # Store references to the threshold indicators so they can be updated whenever the environmental
        # limits change.
        self.min_line = None
        self.max_line = None

        layout = QVBoxLayout()

        layout.addWidget(self.graph)

        self.setLayout(layout)


        
    # Update Graph
        
    # This method adds the latest sensor reading to the graph and refreshes the displayed data. 
    # The graph continuously updates to provide a live visual representation of changing greenhouse
    # conditions.
        
    def update_graph(self, value):

        # Adds the latest reading to the rolling history before redrawing the graph with the updated dataset.
        self.data.append(value)

        self.line.setData(list(self.data))
 
    # Update Threshold Indicators
    
    # This method displays horizontal threshold lines representing the minimum and maximum acceptable
    # environmental values. The indicators help users compare live sensor readings against the current
    # controller settings.

    def set_thresholds(self, minimum=None, maximum=None):

        # Removes any existing threshold indicators before drawing the updated environmental limits.
        if self.min_line:
            self.graph.removeItem(self.min_line)

        if self.max_line:
            self.graph.removeItem(self.max_line)

        # Draws the minimum acceptable environmental threshold using a green dashed line.
        if minimum is not None:
            self.min_line = pg.InfiniteLine(
                pos=minimum,
                angle=0,
                pen=pg.mkPen(
                    color="g",
                    width=2,
                    style=Qt.PenStyle.DashLine
                )
            )
            self.graph.addItem(self.min_line)

        # Draws the maximum acceptable environmental threshold using a red dashed line.
        if maximum is not None:
            self.max_line = pg.InfiniteLine(
                pos=maximum,
                angle=0,
                pen=pg.mkPen(
                    color="r",
                    width=2,
                    style=Qt.PenStyle.DashLine
                )
            )

            self.graph.addItem(self.max_line)
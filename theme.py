"""
theme.py

Application Theme Module

This module defines the visual appearance of the Greenhouse Control System using a custom Qt
stylesheet. The dark theme provides a consistent and modern user interface by styling windows,
buttons, tables, input controls and other graphical components used throughout the application.

"""
# Dark Application Theme

# This stylesheet customises the appearance of the graphical user interface, providing a consistent
# colour scheme and styling for all Qt widgets.

DARK_THEME = """
QWidget {
    background-color: #2b2b2b;
    color: #f0f0f0;
    font-family: "Segoe UI";
    font-size: 13px;
}

QMainWindow {
    background-color: #2b2b2b;
}

/* ==========================================
   Tab Widget Styling
   ========================================== */

QTabWidget::pane {
    border: 1px solid #444;
    border-radius: 8px;
    background-color: #313131;
}

QTabBar::tab {
    background-color: #3b3b3b;
    color: white;
    padding: 10px 20px;
    margin: 2px;
    border-radius: 8px;
}

QTabBar::tab:selected {
    background-color: #2d89ef;
    color: white;
    font-weight: bold;
}

QTabBar::tab:hover {
    background-color: #4b4b4b;
}

/* ==========================================
   Push Button Styling
   ========================================== */

QPushButton {
    background-color: #2d89ef;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 18px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #45a2ff;
}

QPushButton:pressed {
    background-color: #1f6fc1;
}

/* ==========================================
   Group Box Styling
   ========================================== */

QGroupBox {
    border: 2px solid #4c4c4c;
    border-radius: 10px;
    margin-top: 12px;
    font-weight: bold;
    padding: 12px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 5px;
    color: #58a6ff;
    font-size: 15px;
    font-weight: bold;

}

/* ==========================================
   Label Styling
   ========================================== */

QLabel {
    color: #f5f5f5;
}

/* ==========================================
   Spin Box Styling
   ========================================== */

QSpinBox,
QDoubleSpinBox {
    background-color: #3b3b3b;
    border: 1px solid #555;
    border-radius: 6px;
    padding: 5px;
}

/* ==========================================
   Table Styling
   ========================================== */

QTableWidget {
    background-color: #333333;
    border: 1px solid #555;
    gridline-color: #555;
    alternate-background-color: #383838;
    selection-background-color: #2d89ef;
}

QHeaderView::section {
    background-color: #444444;
    color: white;
    padding: 6px;
    border: none;
    font-weight: bold;
}

/* ==========================================
   Scroll Bar Styling
   ========================================== */
QScrollBar:vertical {
    background: #333;
    width: 12px;
}

QScrollBar::handle:vertical {
    background: #666;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #888;
}

QScrollBar:horizontal {
    background: #333;
    height: 12px;
}

QScrollBar::handle:horizontal {
    background: #666;
    border-radius: 5px;
}

/* ==========================================
   Text Input Styling
   ========================================== */
   
QLineEdit {
    background-color: #3b3b3b;
    border: 1px solid #555;
    border-radius: 6px;
    padding: 6px;
}

/* ---------------- Combo Box ---------------- */

QComboBox {
    background-color: #3b3b3b;
    border-radius: 6px;
    padding: 5px;
}
"""
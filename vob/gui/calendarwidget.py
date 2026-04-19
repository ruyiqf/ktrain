#coding:utf-8
import sys
from PyQt5.QtWidgets import QApplication, \
                            QWidget, \
                            QPushButton, \
                            QHBoxLayout, \
                            QVBoxLayout, \
                            QGridLayout, \
                            QLineEdit, \
                            QLabel, \
                            QComboBox, \
                            QMainWindow, \
                            QDockWidget, \
                            QCalendarWidget

from PyQt5.QtGui import QPainter, QPen, QColor, QBrush, QPixmap
from PyQt5.QtCore import Qt

from PyQt5.QtMultimedia import QSound
from PyQt5.QtCore import QTime, QTimer
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from datetime import datetime

import matplotlib.pyplot as plt
import mplfinance as mpf
import numpy as np
import pandas as pd
import click
import talib

class CustomCalendar(QCalendarWidget):
    def __init__(self):
        super().__init__()
        self.selectionChanged.connect(self.on_date_selected)
        self.custom_widget = None

    def on_date_selected(self):
        pass
        # Maybe sometime open a back door for cheating because knowing the future
        """
        selected_date = self.selectedDate() 
        date = datetime(selected_date.year(), selected_date.month(), selected_date.day())
        try:
            idx = self.custom_widget.daily.index.get_loc(date)
            self.custom_widget.begin_idx = idx
            if (idx + 50) < len(self.custom_widget.daily.index):
                self.custom_widget.end_idx = idx + 50
            else:
                self.custom_widget.end_idx = len(self.custom_widget.daily.index)
            idx0 = self.custom_widget.begin_idx
            idx1 = self.custom_widget.end_idx
            newdf = self.custom_widget.daily[idx0:idx1]
            self.custom_widget.redraw_canvas(newdf)
        except Exception as e:
            QMessageBox.warning(self, 'Error Saving File', f'An error occurred: {e}')
        """


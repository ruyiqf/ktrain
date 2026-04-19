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
                            QDockWidget

from PyQt5.QtGui import QPainter, QPen, QColor, QBrush, QPixmap
from PyQt5.QtCore import Qt
from PyQt5.QtMultimedia import QSound
from PyQt5.QtCore import QTime, QTimer
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class MplCanvas(FigureCanvas):
    """
    用于交互式绘图的FigureCanvas子类
    """
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        super(MplCanvas, self).__init__(self.fig)
        self.ax0 = self.fig.add_subplot(2,1,1)
        self.ax1 = self.fig.add_subplot(2,1,2)
        self.start_pos = None

        #绑定鼠标事件
        self.mpl_connect('button_press_event', self.on_press)
        self.mpl_connect('button_release_event', self.on_release)
        self.mpl_connect('motion_nofity_event', self.on_motion)
        self.show()

    def on_press(self, event):
        """鼠标左键按下事件"""
        if event.button == 1:
            self.start_pos =(event.xdata, event.ydata)
            self.line, = self.ax0.plot([self.start_pos[0], self.start_pos[0]],
                                       [self.start_pos[1], self.start_pos[1]], 'r-')
            self.draw()

    def on_motion(self, event):
        """鼠标左键按下并移动事件"""
        if self.start_pos is not None and event.button == 1:
            if event.xdata is not None and event.ydata is not None:
                self.line.set_xdata([self.start_pos[0], event.xdata])
                self.line.set_ydata([self.start_pos[1], event.ydata])
                self.draw()
    
    def on_release(self, event):
        """鼠标左键释放事件"""
        if event.button == 1:
            self.start_pos = None


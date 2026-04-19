#coding:utf-8
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QApplication

class LinePlotter:
    def __init__(self):
        self.app = QApplication([])
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.line = None
        self.start_point = None

        # 绑定鼠标事件
        self.canvas.mpl_connect('button_press_event', self.on_press)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)

        self.canvas.show()

    def on_press(self, event):
        if event.button == 1:  # 左键
            self.start_point = (event.xdata, event.ydata)
            self.line, = self.ax.plot([self.start_point[0], self.start_point[0]],
                                      [self.start_point[1], self.start_point[1]], 'r-')
            self.canvas.draw()

    def on_motion(self, event):
        if self.start_point is not None and event.button == 1:  # 左键按下并移动
            if event.xdata is not None and event.ydata is not None:
                self.line.set_xdata([self.start_point[0], event.xdata])
                self.line.set_ydata([self.start_point[1], event.ydata])
                self.canvas.draw()

    def on_release(self, event):
        if event.button == 1:  # 左键释放
            self.start_point = None

if __name__ == '__main__':
    line_plotter = LinePlotter()
    line_plotter.app.exec_()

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

import matplotlib.pyplot as plt
import mplfinance as mpf
import numpy as np
import pandas as pd
import click
import talib

from PyQt5.QtMultimedia import QSound
from PyQt5.QtCore import QTime, QTimer
from vob import CustomWindow
from vob import LogWatchWidget
from vob import StrategyInfoWidget
from vob import CustomCalendar

class MainWindow(QMainWindow):
    def __init__(self, stkid):
        super().__init__()
        self.setWindowTitle('K线训练')
        self.setGeometry(100, 100, 300, 700)
        self.logWatch = LogWatchWidget()
        self.calendarWidget = CustomCalendar()
        self.customWidget = CustomWindow(stkid)
        self.strategyWidget = StrategyInfoWidget(stkid)
        self.strategyWidget.log_watch = self.logWatch
        self.customWidget.strategy_info = self.strategyWidget
        self.customWidget.log_watch = self.logWatch
        self.customWidget.calendar_widget = self.calendarWidget
        self.strategyWidget.custom_widget = self.customWidget
        self.initUI()

    def initUI(self):
        """初始化界面"""
        #添加标的行情界面
        dockQuote = QDockWidget("标的行情")  
        dockQuote.setFeatures(QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetMovable)
        dockQuote.setAllowedAreas(Qt.TopDockWidgetArea)
        dockQuote.setWidget(self.customWidget)
        self.addDockWidget(Qt.TopDockWidgetArea, dockQuote)
        #添加操作日志界面
        dockLog = QDockWidget("日志")
        dockLog.setFeatures(QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetMovable)
        dockLog.setAllowedAreas(Qt.BottomDockWidgetArea)
        dockLog.setWidget(self.logWatch)
        self.addDockWidget(Qt.TopDockWidgetArea, dockLog)
        #添加策略界面
        dockStrategy = QDockWidget("策略信息")
        dockStrategy.setFeatures(QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetMovable)
        dockStrategy.setAllowedAreas(Qt.BottomDockWidgetArea)
        dockStrategy.setWidget(self.strategyWidget)
        self.addDockWidget(Qt.BottomDockWidgetArea, dockStrategy)
        #添加日历界面
        dockCalendar = QDockWidget("日历")
        dockCalendar.setFeatures(QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetMovable)
        dockCalendar.setAllowedAreas(Qt.BottomDockWidgetArea)
        dockCalendar.setWidget(self.calendarWidget)
        self.addDockWidget(Qt.BottomDockWidgetArea, dockCalendar)

@click.group()
@click.option('-v', '--verbose', count=True)
@click.help_option('-h', '--help')
@click.pass_context
def cli(ctx, verbose):
    ctx.obj['VERBOSE'] = verbose

def entry_point():
    cli(obj={})

@cli.command()
@click.help_option('-h', '--help')
@click.option('-stk', '--stk-id', type=click.STRING)
def ktrain(**kwargs):
    """K线训练功能"""
    app = QApplication(sys.argv)
    window = MainWindow(kwargs['stk_id'])
    window.show()
    sys.exit(app.exec_())
    
if __name__ == '__main__':
    entry_point()


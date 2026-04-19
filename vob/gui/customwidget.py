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
from PyQt5.QtCore import QTime, QTimer, QDate
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

import matplotlib.pyplot as plt
import mplfinance as mpf
import numpy as np
import pandas as pd
import click
import talib

class CustomWindow(QWidget):
    def __init__(self, stkid):
        super().__init__()
        #标的名称
        self.stkid = stkid
        self.start_point = None
        self.line = None
        #保存直线对象
        self.lines = list()
        #策略信息对象
        self.strategy_info = None
        #日历对象
        self.calendar_widget = None
        self.initUI()

    def initUI(self):
        #创建一个matplotlib图形
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        #绑定鼠标事件
        self.canvas.mpl_connect('button_press_event', self.on_press)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)

        self.ax0 = self.figure.add_subplot(2,1,1)
        self.ax1 = self.figure.add_subplot(2,1,2)
        self.layout = QVBoxLayout()

        self.button = QPushButton('点击刷新')
        self.button.clicked.connect(self.refresh)

        #添加20日线按钮
        self.button4price20 = QPushButton('价格20日线')
        self.button4price20.clicked.connect(self.display_price20)
        self.button4volume20 = QPushButton('成交量20日线')
        self.button4volume20.clicked.connect(self.display_volume20)
        self.button4ruler = QPushButton('标记线')
        self.button4ruler.clicked.connect(self.display_ruler)
        self.button4clean = QPushButton('清除')
        self.button4clean.clicked.connect(self.clean_ruler)
        self.hlayout = QHBoxLayout()
        self.hlayout.addWidget(self.button4price20)
        self.hlayout.addWidget(self.button4volume20)
        self.hlayout.addWidget(self.button4ruler)
        self.hlayout.addWidget(self.button4clean)
        #添加显示和影藏20线的标记
        self.price20_flag = False
        self.volume20_flag = False
        self.ruler_flag = True
        
        #创建一个QT布局并添加画布
        self.layout.addWidget(self.canvas)
        self.layout.addWidget(self.button)
        self.layout.addLayout(self.hlayout)

        #创建K线
        self.daily = pd.read_csv('~/hazq/volumetest/%s_day.csv' % self.stkid, index_col=0,  parse_dates=True)
        self.daily['open'] = self.daily['open'].astype(float)
        self.daily['high'] = self.daily['high'].astype(float)
        self.daily['low'] = self.daily['low'].astype(float)
        self.daily['close'] = self.daily['close'].astype(float)
        self.daily['volume'] = self.daily['volume'].astype(float)
        self.daily['ts'] = self.daily.index
        print(self.daily.index)
        #计算20日线
        self.daily['cma'] = talib.MA(np.array(self.daily.close), timeperiod=20, matype=0)
        self.daily['vma'] = talib.MA(np.array(self.daily.volume), timeperiod=20, matype=0)
        #创建起始下标和结束下标(默认50根K线窗口)
        self.begin_idx = 0
        self.end_idx = 50

        newdf = self.daily[self.begin_idx:self.end_idx]
        mpf.plot(newdf, type='candle', ax=self.ax0)
        self.ax1.bar(newdf.index, newdf['volume'])
        self.setLayout(self.layout)

    def refresh(self):
        self.begin_idx += 1
        self.end_idx += 1
        if self.end_idx < len(self.daily.index):
            #数据没有结束(重画K线)
            newdf = self.daily[self.begin_idx:self.end_idx]
            self.redraw_canvas(newdf)
            #更新KBar
            self.update_kbar(newdf.iloc[-1])
            #更新交易日历
            now_date = newdf.index[-1]
            specific_date = QDate(now_date.year, now_date.month, now_date.day)
            self.calendar_widget.setSelectedDate(specific_date)
            #重新计算仓位情况
            if self.strategy_info.pos_struct == None:
                self.log_watch.writeLog("Has not set postion")
            else:
                self.strategy_info.pos_struct.cal_pnl(newdf.iloc[-1])
                if self.strategy_info.pos_struct.trigger_slflag == True:
                    #已经触发止损卖出
                    self.strategy_info._bsflag = 0
                    self.strategy_info.pos_struct.trigger_slflag = False
                    r = self.strategy_info.pos_struct.stop_ratio
                    logstr = 'Already stop loss:%f,sp:%f' % (r, newdf.iloc[-1]['close'])
                    self.log_watch.writeLog(logstr, 'W')
                #重置账户
                self.strategy_info.assetEdit.setText('%.2f' % self.strategy_info.pos_struct.asset)
                self.strategy_info.cashEdit.setText('%.2f' % self.strategy_info.pos_struct.cash)
                self.strategy_info.stkEdit.setText('%.2f' % (self.strategy_info.pos_struct.asset -
                    self.strategy_info.pos_struct.cash))
                #设置最高权益(提示是否移动止损)
                if self.strategy_info.pos_struct.pos > 0:
                    posdata = self.strategy_info.pos_struct
                    r = self.strategy_info._move_stoploss_ratio
                    if posdata.asset < posdata.max_asset * (1 - r):
                        self.strategy_info.maxAssetEdit.setStyleSheet("QLineEdit { color: red; }")
                        self.strategy_info.maxAssetEdit.setText('%.2f' % posdata.max_asset)
                    else:
                        oss = self.strategy_info.maxAssetOss
                        self.strategy_info.maxAssetEdit.setStyleSheet(oss)
                        self.strategy_info.maxAssetEdit.setText('%.2f' % posdata.max_asset)
                else:
                    oss = self.strategy_info.maxAssetOss
                    self.strategy_info.maxAssetEdit.setStyleSheet(oss)
                    self.strategy_info.maxAssetEdit.setText('')

    def update_kbar(self, data):
        """更新KBar信息
        :data:单日数据
        """
        self.strategy_info.strategyDateEdit.setText('%s' % str(data.name))
        self.strategy_info.dailyHighPrice.setText('%.3f' % data.high)
        self.strategy_info.dailyLowPrice.setText('%.3f' % data.low)
        self.strategy_info.dailyOpenPrice.setText('%.3f' % data.open)
        self.strategy_info.dailyClosePrice.setText('%.3f' % data.close)

    def redraw_canvas(self, newdf):
        """重画画布"""
        self.ax0.clear()
        self.ax1.clear()
        if ((self.price20_flag == True) and
            (self.volume20_flag == True)):
            add_plot = [mpf.make_addplot(newdf['cma'], panel=0, ax=self.ax0)]
            mpf.plot(newdf, type='candle', ax=self.ax0, addplot=add_plot)
            self.ax1.bar(newdf.index, newdf['volume']) 
            self.ax1.plot(newdf.index, newdf['vma'])
        elif ((self.price20_flag == True) and
              (self.volume20_flag == False)):
            add_plot = [mpf.make_addplot(newdf['cma'], panel=0, ax=self.ax0)]
            mpf.plot(newdf, type='candle', ax=self.ax0, addplot=add_plot)
            self.ax1.bar(newdf.index, newdf['volume'])
        elif ((self.price20_flag == False) and
              (self.volume20_flag == True)):
            mpf.plot(newdf, type='candle', ax=self.ax0)
            self.ax1.bar(newdf.index, newdf['volume'])
            self.ax1.plot(newdf.index, newdf['vma'])
        elif ((self.price20_flag == False) and
              (self.volume20_flag == False)):
            mpf.plot(newdf, type='candle', ax=self.ax0)
            self.ax1.bar(newdf.index, newdf['volume'])
        #重绘直线
        if self.ruler_flag:
            for ax, line in self.lines:
                xdata, ydata = line.get_xdata(), line.get_ydata()
                ax.plot([xdata[0], xdata[-1]], [ydata[0], ydata[-1]], 'r-')
        self.canvas.draw()

    def display_price20(self):
        """显示或隐藏价格20日线"""
        self.price20_flag = not self.price20_flag
        newdf = self.daily[self.begin_idx:self.end_idx]
        self.redraw_canvas(newdf)
        
    def display_volume20(self):
        """显示或隐藏成交量20日线"""
        self.volume20_flag = not self.volume20_flag
        newdf = self.daily[self.begin_idx:self.end_idx]
        self.redraw_canvas(newdf)

    def display_ruler(self):
        """显示或隐藏标尺"""
        self.ruler_flag = not self.ruler_flag
        newdf = self.daily[self.begin_idx:self.end_idx]
        self.redraw_canvas(newdf)

    def clean_ruler(self):
        """清空标尺"""
        self.lines = []

    def closeEvent(self, event):
        pass       

    def plot_line(self, start, end, axnum=0):
        if axnum == 0:
            self.line, = self.ax0.plot([start[0], end[0]], [start[1], end[1]], 'r-')
        elif axnum == 1:
            self.line, = self.ax1.plot([start[0], end[0]], [start[1], end[1]], 'r-')
        self.canvas.draw()
        
    def on_press(self, event):
        """鼠标左键按下事件"""
        if event.button == 1:
            self.start_point = (event.xdata, event.ydata) if event.xdata else None
            if self.start_point:
                if event.inaxes == self.ax0:
                    self.plot_line(self.start_point, self.start_point, axnum=0)
                    if self.line is not None:
                        self.lines.append((self.ax0, self.line))
                elif event.inaxes == self.ax1:
                    self.plot_line(self.start_point, self.start_point, axnum=1)
                    if self.line is not None:
                        self.lines.append((self.ax1, self.line))
        elif event.button == 3:
            #右键按下事件找出对应的Bar线
            idx_bar = round(event.xdata)
            newdf = self.daily[self.begin_idx:self.end_idx]
            if idx_bar < len(newdf.index):
                data = newdf.iloc[idx_bar]
                #填充策略信息类
                self.update_kbar(data)

    def on_motion(self, event):
        """鼠标左键按下并移动事件"""
        if self.start_point is not None and event.button == 1:
            if event.xdata is not None and event.ydata is not None:
                self.line.set_xdata([self.start_point[0], event.xdata])
                self.line.set_ydata([self.start_point[1], event.ydata])
                self.canvas.draw_idle()
    
    def on_release(self, event):
        """鼠标左键释放事件"""
        if event.button == 1:
            if self.start_point and event.xdata:
                end_point = (event.xdata, event.ydata)
                if event.inaxes == self.ax0:
                    self.plot_line(self.start_point, end_point, axnum=0)
                elif event.inaxes == self.ax1:
                    self.plot_line(self.start_point, end_point, axnum=1)
                self.start_point = None


# -*- coding: utf-8 -*-
import sys
import os
import pickle
from PyQt5.QtCore import Qt, \
                         pyqtSignal, \
                         QDate
                         
from PyQt5.QtWidgets import QWidget, \
    QComboBox, \
    QLabel, \
    QPushButton, \
    QVBoxLayout, \
    QHBoxLayout, \
    QFrame, \
    QGridLayout, \
    QLineEdit, \
    QFileDialog, \
    QMessageBox

from ..strategy import PosStruct

class StrategyInfoWidget(QWidget):

    def __init__(self, stkid):
        super(StrategyInfoWidget, self).__init__()

        #读取K线定位器数据
        self.strategyDate = QLabel("日期:")
        self.strategyDateEdit = QLineEdit()
        self.strategyDateEdit.setReadOnly(True)
        self.dailyHigh = QLabel("最高价:")
        self.dailyHighPrice = QLineEdit()
        self.dailyHighPrice.setReadOnly(True)

        self.dailyLow = QLabel("最低价:")
        self.dailyLowPrice = QLineEdit()
        self.dailyLowPrice.setReadOnly(True)

        self.dailyOpen = QLabel("开盘价:")
        self.dailyOpenPrice = QLineEdit()
        self.dailyOpenPrice.setReadOnly(True)

        self.dailyClose = QLabel("收盘价:")
        self.dailyClosePrice = QLineEdit()
        self.dailyClosePrice.setReadOnly(True)

        self.assetNum = QLabel("权益:")
        self.assetEdit = QLineEdit()
        self.assetEdit.setReadOnly(True)

        self.cashNum = QLabel("现金:")
        self.cashEdit = QLineEdit()
        self.cashEdit.setReadOnly(True)

        self.stkMarket = QLabel("证券市值:")
        self.stkEdit = QLineEdit()
        self.stkEdit.setReadOnly(True)

        self.winLabel = QLabel("胜率:")
        self.winRatioEdit = QLineEdit()
        self.winRatioEdit.setReadOnly(True)

        self.oddsLabel = QLabel("赔率:")
        self.oddsEdit = QLineEdit()
        self.oddsEdit.setReadOnly(True)

        self.initcapLabel = QLabel("初始资金:")
        self.initcapEdit = QLineEdit()
        self.stoplossLabel = QLabel("止损率:")
        self.stoplossEdit = QLineEdit()
        self.commitButton  = QPushButton("点击确定")
        self.commitButton.clicked.connect(self.build_pos)

        self.buyButton = QPushButton("买入")
        self.buyButton.clicked.connect(self.buy_stk)
        self.buyPrice = QLineEdit()
        self.buyPrice.setReadOnly(True)
        self.sellButton = QPushButton("卖出")
        self.sellButton.clicked.connect(self.sell_stk)
        self.sellPrice  = QLineEdit()
        self.sellPrice.setReadOnly(True)

        self.readArchive = QPushButton("读档")
        self.readArchive.clicked.connect(self.load_archive)
        self.saveArchive = QPushButton("存档")
        self.saveArchive.clicked.connect(self.save_archive)

        self.moveStopLabel = QLabel("移动止损")
        self.moveStopEdit = QLineEdit()
        self.moveStopEdit.returnPressed.connect(self.on_enter_pressed)
        self.maxAssetLabel = QLabel("最高点")
        self.maxAssetEdit = QLineEdit()
        self.maxAssetEdit.setReadOnly(True)
        self.maxAssetOss = self.maxAssetEdit.styleSheet()

        self.line = QFrame()
        self.line.setFrameShape(QFrame.HLine)
        self.line.setFrameShadow(QFrame.Sunken)

        #策略相关数据结构
        self.custom_widget = None
        self.pos_struct = None
        #标的名称
        self.stkid = stkid
        #日志组件
        self.log_watch = None
        #策略的买入卖出标记[0,1]
        self._bsflag = 0
        #移动止损率(默认10%)
        self._move_stoploss_ratio = 0.1

        gridLayout = QGridLayout()
        row = 0
        gridLayout.addWidget(self.strategyDate, row, 0, 1, 1)
        gridLayout.addWidget(self.strategyDateEdit, row, 1, 1, 3)

        row += 1
        gridLayout.addWidget(self.dailyHigh, row, 0, 1, 1)
        gridLayout.addWidget(self.dailyHighPrice, row, 1, 1, 1)
        gridLayout.addWidget(self.dailyLow, row, 2, 1, 1)
        gridLayout.addWidget(self.dailyLowPrice, row, 3, 1, 1)

        row += 1
        gridLayout.addWidget(self.dailyOpen, row, 0, 1, 1)
        gridLayout.addWidget(self.dailyOpenPrice, row, 1, 1, 1)
        gridLayout.addWidget(self.dailyClose, row, 2, 1, 1)
        gridLayout.addWidget(self.dailyClosePrice, row, 3, 1, 1)

        hLayout1 = QHBoxLayout()
        hLayout1.addWidget(self.assetNum)
        hLayout1.addWidget(self.assetEdit)
        hLayout1.addWidget(self.cashNum)
        hLayout1.addWidget(self.cashEdit)
        hLayout1.addWidget(self.stkMarket)
        hLayout1.addWidget(self.stkEdit)
        hLayout1.addWidget(self.winLabel)
        hLayout1.addWidget(self.winRatioEdit)
        hLayout1.addWidget(self.oddsLabel)
        hLayout1.addWidget(self.oddsEdit)

        hLayout2 = QHBoxLayout()
        hLayout2.addWidget(self.initcapLabel)
        hLayout2.addWidget(self.initcapEdit)
        hLayout2.addWidget(self.stoplossLabel)
        hLayout2.addWidget(self.stoplossEdit)
        hLayout2.addWidget(self.commitButton)

        hLayout3 = QHBoxLayout()
        hLayout3.addWidget(self.buyButton)
        hLayout3.addWidget(self.buyPrice)
        hLayout3.addWidget(self.sellButton)
        hLayout3.addWidget(self.sellPrice)
        hLayout3.addWidget(self.readArchive)
        hLayout3.addWidget(self.saveArchive)

        hLayout4 = QHBoxLayout()
        hLayout4.addWidget(self.moveStopLabel)
        hLayout4.addWidget(self.moveStopEdit)
        hLayout4.addWidget(self.maxAssetLabel)
        hLayout4.addWidget(self.maxAssetEdit)

        self.__vLayout = QVBoxLayout()
        self.__vLayout.addLayout(gridLayout)
        self.__vLayout.addSpacing(10)
        self.__vLayout.addWidget(self.line)
        self.__vLayout.addLayout(hLayout1)
        self.__vLayout.addLayout(hLayout2)
        self.__vLayout.addLayout(hLayout3)
        self.__vLayout.addLayout(hLayout4)
        self.setLayout(self.__vLayout)
        self.show()

    def build_pos(self):
        """建立持仓信息"""
        self.pos_struct = PosStruct(float(self.initcapEdit.text()))
        self.pos_struct.stop_ratio = float(self.stoplossEdit.text())
        self.pos_struct.stkid = self.stkid
        #设置账户基本值
        self.assetEdit.setText('%.2f' % self.pos_struct.asset)
        self.cashEdit.setText('%.2f' % self.pos_struct.cash)
        self.stkEdit.setText('0')

    def buy_stk(self):
        """买入标的"""
        if ((self.pos_struct is not None) and
            (self._bsflag == 0)):
            begin_idx = self.custom_widget.begin_idx
            end_idx = self.custom_widget.end_idx
            newdf = self.custom_widget.daily[begin_idx:end_idx]
            self.pos_struct.buy_stk(newdf.iloc[-1])
            self.buyPrice.setText("%.3f" % newdf.iloc[-1]['close'])
            #重置账户
            self.assetEdit.setText('%.2f' % self.pos_struct.asset)
            self.cashEdit.setText('%.2f' % self.pos_struct.cash)
            self.stkEdit.setText('%.2f' % (self.pos_struct.asset - self.pos_struct.cash))
            #写入日志组件
            logstr = 'Buy stk:%s,asset:%f,bp:%f,bsflag:%s,ts:%s' % (self.stkid,
                self.pos_struct.asset, self.pos_struct.buyprice, self.pos_struct.bsflag,
                newdf.iloc[-1].ts)
            self.log_watch.writeLog(logstr)
            self._bsflag = 1

    def sell_stk(self):
        """卖出标的"""
        if ((self.pos_struct is not None) and
            (self._bsflag == 1)):
            begin_idx = self.custom_widget.begin_idx
            end_idx = self.custom_widget.end_idx
            newdf = self.custom_widget.daily[begin_idx:end_idx]
            self.pos_struct.sell_stk(newdf.iloc[-1])
            self.sellPrice.setText("%.3f" % newdf.iloc[-1]['close'])
            #重置账户
            self.assetEdit.setText('%.2f' % self.pos_struct.asset)
            self.cashEdit.setText('%.2f' % self.pos_struct.cash)
            self.stkEdit.setText('%.2f' % (self.pos_struct.asset - self.pos_struct.cash))
            #计算胜率和赔率
            b, p = self.__cal_win_bet()
            self.winRatioEdit.setText('%.2f' % p)
            self.oddsEdit.setText('%.2f' % b)
            #写入日志组件
            logstr = 'Sell stk:%s,asset:%f,bp:%f,bsflag:%s,ts:%s' % (self.stkid,
                self.pos_struct.asset, self.pos_struct.buyprice, self.pos_struct.bsflag,
                newdf.iloc[-1].ts)
            self.log_watch.writeLog(logstr, 'W')
            self._bsflag = 0

    def __cal_win_bet(self):
        """计算胜率和赔率"""
        win_cnt = 0
        loss_cnt = 0
        win_amt = 0
        loss_amt = 0
        b = 0
        p = 0
        for elt in self.pos_struct.delivery_sheet:
            if elt.wl_flag == True:
                win_cnt += 1
                win_amt += elt.pnl
            else:
                loss_cnt += 1
                loss_amt += abs(elt.pnl)
        if ((win_cnt > 0) and
            (loss_cnt > 0)):
            #盈亏次数同时大于0计算仓位
            if (loss_amt / loss_cnt) > 0:
                b = (win_amt / win_cnt) / (loss_amt / loss_cnt)
                p = win_cnt / (win_cnt + loss_cnt)
        elif ((win_cnt > 0) and (loss_cnt == 0)):
            p = 1
        return (b, p)

    def save_archive(self):
        """存档功能"""
        #创建标的目录
        stkid_dir = os.path.join('./data/', self.stkid)
        if not os.path.exists(stkid_dir):
            os.mkdir(stkid_dir)
        try:
            if self.custom_widget is not None:
                save_data = dict()
                save_data['stkid'] = self.stkid
                save_data['startpoint'] = self.custom_widget.start_point
                save_data['lines'] = self.custom_widget.lines
                save_data['price20flag'] = self.custom_widget.price20_flag
                save_data['volume20flag'] = self.custom_widget.volume20_flag
                save_data['rulerflag'] = self.custom_widget.ruler_flag
                save_data['daily'] = self.custom_widget.daily
                save_data['beginidx'] = self.custom_widget.begin_idx
                save_data['endidx'] = self.custom_widget.end_idx
                save_data['bsflag'] = self._bsflag
                save_data['moveslr'] = self._move_stoploss_ratio
                with open(os.path.join(stkid_dir, 'customobj.pkl'), 'wb') as f:
                    pickle.dump(save_data, f)
            if self.pos_struct is not None: 
                with open(os.path.join(stkid_dir, 'posobj.pkl'), 'wb') as f:
                    pickle.dump(self.pos_struct, f)
            QMessageBox.information(self, 'Save Successful',
                'Customobj and Posobj have been saved successfully.')
        except Exception as e:
            QMessageBox.warning(self, 'Error Saving File', f'An error occurred: {e}')

    def load_archive(self):
        """读档功能"""
        stkid_dir = os.path.join('./data/', self.stkid)
        try:
            if os.path.exists(os.path.join(stkid_dir, 'customobj.pkl')):
                with open(os.path.join(stkid_dir, 'customobj.pkl'), 'rb') as f:
                    custom_obj = pickle.load(f)
                    #重置CustomWidget
                    self.custom_widget.price20_flag = custom_obj['price20flag']
                    self.custom_widget.volume20_flag = custom_obj['volume20flag']
                    self.custom_widget.ruler_flag = custom_obj['rulerflag']
                    self.custom_widget.daily = custom_obj['daily']
                    self.custom_widget.begin_idx = custom_obj['beginidx']
                    self.custom_widget.end_idx = custom_obj['endidx']
                    newdf = custom_obj['daily'][custom_obj['beginidx']:custom_obj['endidx']]
                    #调整交易时间到最新的K线
                    self.custom_widget.update_kbar(newdf.iloc[-1])
                    now_date = newdf.index[-1]
                    specific_date = QDate(now_date.year, now_date.month, now_date.day)
                    self.custom_widget.calendar_widget.setSelectedDate(specific_date)
                    self.custom_widget.redraw_canvas(newdf)
                    self._bsflag = custom_obj['bsflag']
                    self._move_stoploss_ratio = custom_obj['moveslr']
            if os.path.exists(os.path.join(stkid_dir, 'posobj.pkl')):
                with open(os.path.join(stkid_dir, 'posobj.pkl'), 'rb') as f:
                    pos_obj = pickle.load(f)
                    #重置仓位
                    self.pos_struct = pos_obj
                    #重置账户
                    self.assetEdit.setText('%.2f' % pos_obj.asset)
                    self.cashEdit.setText('%.2f' % pos_obj.cash)
                    self.stkEdit.setText('%.2f' % (pos_obj.asset - pos_obj.cash))
                    self.initcapEdit.setText('%.2f' % pos_obj.ic)
                    self.stoplossEdit.setText('%.2f' % pos_obj.stop_ratio)
            QMessageBox.information(self, 'Load Successful',
                'Customobj and Posobj have been loaded successfully.')
        except Exception as e:
            QMessageBox.warning(self, 'Error loading File', f'An error occurred: {e}')

    def on_enter_pressed(self):
        """移动止损的Enter触发事件"""
        if self.pos_struct is not None:
            self._move_stoploss_ratio = float(self.moveStopEdit.text())
            logstr = 'Set move stop loss ratio:%.2f' % self._move_stoploss_ratio
            self.log_watch.writeLog(logstr, 'E')

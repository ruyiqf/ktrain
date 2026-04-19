# -*- coding: utf-8 -*-
import sys
from PyQt5.QtGui import QTextCursor
from PyQt5.QtCore import Qt, \
                         pyqtSignal
                         
from PyQt5.QtWidgets import QWidget, \
                            QVBoxLayout, \
                            QTextEdit

class LogWatchWidget(QWidget):
    
    __writeSignal = pyqtSignal(str, str)
        
    def __init__(self, parent=None):
        super(LogWatchWidget, self).__init__(parent)

        self.logTextEdit = QTextEdit()
        self.logTextEdit.setReadOnly(True)        
        self.logTextEdit.setStyleSheet("QTextEdit { background: black }")

        vBoxLayout = QVBoxLayout()
        vBoxLayout.addWidget(self.logTextEdit)
        self.setLayout(vBoxLayout)
        
        self.__writeSignal.connect(self.__writeSignalCall)
        self.show()
   
    def __writeSignalCall(self, strcolor, str):
        if strcolor == 'white':
            self.logTextEdit.setTextColor(Qt.white)
        elif strcolor == 'yellow':
            self.logTextEdit.setTextColor(Qt.yellow)
        elif strcolor == 'red':
            self.logTextEdit.setTextColor(Qt.red)
            
        self.logTextEdit.append(str)       
        self.logTextEdit.moveCursor(QTextCursor.End)
        
    #level 'I':正常log 'W':警告log 'E':错误log    
    def writeLog(self, str, level = 'I'):
        if level == 'I':
            self.__writeSignal.emit('white', str)
        elif level == 'W':
            self.__writeSignal.emit('yellow', str)
        elif level == 'E':
            self.__writeSignal.emit('red', str)    
        

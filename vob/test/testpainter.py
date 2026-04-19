#coding:utf-8
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QAction, QLabel, QVBoxLayout, QWidget
from PyQt5.QtGui import QPainter, QPen, QColor, QBrush
from PyQt5.QtCore import Qt
 
class CustomWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.start_pos = None
        self.end_pos = None
        self.is_painting = False
 
    def initUI(self):
        self.setGeometry(300, 300, 280, 270)
        self.setWindowTitle('Custom Paint Event Example')
        self.show()

    def mousePressEvent(self, event):
        self.start_pos = event.pos()
        self.is_painting = True

    def mouseMoveEvent(self, event):
        self.end_pos = event.pos()
        self.update()
        
    def mouseReleaseEvent(self, event):
        self.is_painting = False

    def paintEvent(self, event):
        super(CustomWindow, self).paintEvent(event)
        if self.is_painting == True:
            painter = QPainter(self)
            painter.setPen(Qt.red)
            painter.setBrush(QBrush(QColor(255, 175, 175), Qt.SolidPattern))
            painter.drawLine(self.start_pos.x(), self.start_pos.y(),
                             self.end_pos.x(), self.end_pos.y())
 
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CustomWindow()
    sys.exit(app.exec_())

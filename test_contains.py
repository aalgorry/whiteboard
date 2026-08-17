from PyQt6.QtWidgets import QApplication, QGraphicsScene, QGraphicsView, QGraphicsTextItem
from PyQt6.QtGui import QPainterPath
from PyQt6.QtCore import QPointF
import sys

app = QApplication(sys.argv)

class MyText(QGraphicsTextItem):
    def boundingRect(self):
        r = super().boundingRect()
        r.setHeight(100)
        return r
    def shape(self):
        p = QPainterPath()
        p.addRect(self.boundingRect())
        return p
    def contains(self, point):
        return self.shape().contains(point)

t = MyText("hello")
print("Contains 10,10 (text):", t.contains(QPointF(10, 10)))
print("Contains 10,80 (empty space):", t.contains(QPointF(10, 80)))

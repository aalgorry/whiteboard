from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsPolygonItem
from PyQt6.QtCore import Qt, QLineF, QPointF, QRectF
from PyQt6.QtGui import QPolygonF
import math

class BaseShapeConfig:
    def setup_flags(self):
        self.setFlags(
            self.GraphicsItemFlag.ItemIsSelectable |
            self.GraphicsItemFlag.ItemIsMovable |
            self.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)

class RectItem(QGraphicsRectItem, BaseShapeConfig):
    def __init__(self, x, y, w, h, parent=None):
        super().__init__(x, y, w, h, parent)
        self.setup_flags()

    def update_geometry(self, start_pos: QPointF, current_pos: QPointF):
        rect = QRectF(start_pos, current_pos).normalized()
        self.setRect(rect)

class SquareItem(QGraphicsRectItem, BaseShapeConfig):
    def __init__(self, x, y, w, h, parent=None):
        super().__init__(x, y, w, h, parent)
        self.setup_flags()

    def update_geometry(self, start_pos: QPointF, current_pos: QPointF):
        # Force 1:1 aspect ratio
        rect = QRectF(start_pos, current_pos).normalized()
        side = max(rect.width(), rect.height())
        
        # Determine direction
        dx = 1 if current_pos.x() > start_pos.x() else -1
        dy = 1 if current_pos.y() > start_pos.y() else -1
        
        new_rect = QRectF(start_pos.x(), start_pos.y(), side * dx, side * dy).normalized()
        self.setRect(new_rect)

class EllipseItem(QGraphicsEllipseItem, BaseShapeConfig):
    def __init__(self, x, y, w, h, parent=None):
        super().__init__(x, y, w, h, parent)
        self.setup_flags()

    def update_geometry(self, start_pos: QPointF, current_pos: QPointF):
        rect = QRectF(start_pos, current_pos).normalized()
        self.setRect(rect)

class CircleItem(QGraphicsEllipseItem, BaseShapeConfig):
    def __init__(self, x, y, w, h, parent=None):
        super().__init__(x, y, w, h, parent)
        self.setup_flags()

    def update_geometry(self, start_pos: QPointF, current_pos: QPointF):
        rect = QRectF(start_pos, current_pos).normalized()
        side = max(rect.width(), rect.height())
        
        dx = 1 if current_pos.x() > start_pos.x() else -1
        dy = 1 if current_pos.y() > start_pos.y() else -1
        
        new_rect = QRectF(start_pos.x(), start_pos.y(), side * dx, side * dy).normalized()
        self.setRect(new_rect)

class LineItem(QGraphicsLineItem, BaseShapeConfig):
    def __init__(self, p1: QPointF, p2: QPointF, parent=None):
        super().__init__(QLineF(p1, p2), parent)
        self.setup_flags()

    def update_end_point(self, current_pos: QPointF):
        line = self.line()
        line.setP2(current_pos)
        self.setLine(line)

class RightTriangleItem(QGraphicsPolygonItem, BaseShapeConfig):
    def __init__(self, start_pos: QPointF, current_pos: QPointF, parent=None):
        super().__init__(parent)
        self.setup_flags()
        self.start_pos = start_pos
        self.update_end_point(current_pos)

    def update_end_point(self, current_pos: QPointF):
        # A right triangle given a bounding box from start_pos to current_pos
        polygon = QPolygonF([
            self.start_pos,
            QPointF(self.start_pos.x(), current_pos.y()),
            current_pos
        ])
        self.setPolygon(polygon)

class EquilateralTriangleItem(QGraphicsPolygonItem, BaseShapeConfig):
    def __init__(self, start_pos: QPointF, current_pos: QPointF, parent=None):
        super().__init__(parent)
        self.setup_flags()
        self.start_pos = start_pos
        self.update_end_point(current_pos)

    def update_end_point(self, current_pos: QPointF):
        # Calculate equilateral triangle based on the base width
        rect = QRectF(self.start_pos, current_pos).normalized()
        width = rect.width()
        height = width * (math.sqrt(3) / 2) # Height of equilateral triangle
        
        # Center the top point
        top_x = rect.left() + width / 2
        top_y = rect.top()
        
        bottom_left = QPointF(rect.left(), rect.top() + height)
        bottom_right = QPointF(rect.right(), rect.top() + height)
        top = QPointF(top_x, top_y)
        
        polygon = QPolygonF([top, bottom_right, bottom_left])
        self.setPolygon(polygon)

from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsItem, QGraphicsEllipseItem
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QBrush, QPen, QColor

class ResizeHandle(QGraphicsRectItem):
    def __init__(self, position, target_item, scene):
        super().__init__(-6, -6, 12, 12)
        self.position = position  # 'top_left', 'top_right', 'bottom_left', 'bottom_right'
        self.target_item = target_item
        self.scene_ref = scene
        
        self.setBrush(QBrush(QColor(25, 118, 210)))  # Modern Blue
        self.setPen(QPen(QColor(255, 255, 255), 2))
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable | QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setZValue(9999)
        
        self._set_cursor()
        self.update_position()
        
        self.start_pos = None
        self.start_scale = 1.0
        self.start_center = None

    def _set_cursor(self):
        if self.position in ('top_left', 'bottom_right'):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        else:
            self.setCursor(Qt.CursorShape.SizeBDiagCursor)

    def update_position(self):
        if not self.target_item:
            return
            
        rect = self.target_item.boundingRect()
        if self.position == 'top_left':
            pt = rect.topLeft()
        elif self.position == 'top_right':
            pt = rect.topRight()
        elif self.position == 'bottom_left':
            pt = rect.bottomLeft()
        elif self.position == 'bottom_right':
            pt = rect.bottomRight()
            
        self.setPos(self.target_item.mapToScene(pt))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.scenePos()
            self.start_scale = self.target_item.scale()
            
            # Set transform origin to center so it scales symmetrically
            local_center = self.target_item.boundingRect().center()
            self.target_item.setTransformOriginPoint(local_center)
            
            self.start_center = self.target_item.mapToScene(local_center)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.start_pos is not None:
            import math
            current_pos = event.scenePos()
            
            # Distance from center
            dx1 = self.start_pos.x() - self.start_center.x()
            dy1 = self.start_pos.y() - self.start_center.y()
            old_dist = math.hypot(dx1, dy1)
            
            dx2 = current_pos.x() - self.start_center.x()
            dy2 = current_pos.y() - self.start_center.y()
            new_dist = math.hypot(dx2, dy2)
            
            if old_dist > 0.1:
                scale_factor = new_dist / old_dist
                new_scale = self.start_scale * scale_factor
                new_scale = max(0.1, min(50.0, new_scale))  # limit scale
                
                self.target_item.setScale(new_scale)
                self.scene_ref.update_handles()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.start_pos = None
        super().mouseReleaseEvent(event)

class RotateHandle(QGraphicsEllipseItem):
    def __init__(self, target_item, scene):
        super().__init__(-6, -6, 12, 12)
        self.target_item = target_item
        self.scene_ref = scene
        
        self.setBrush(QBrush(QColor(76, 175, 80)))  # Modern Green
        self.setPen(QPen(QColor(255, 255, 255), 2))
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable | QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setZValue(9999)
        self.setCursor(Qt.CursorShape.CrossCursor)
        
        self.update_position()
        self.start_pos = None
        self.center_scene = None

    def update_position(self):
        if not self.target_item: return
        rect = self.target_item.boundingRect()
        # Place it 30 pixels above the top center
        pt = QPointF(rect.center().x(), rect.top() - 30)
        self.setPos(self.target_item.mapToScene(pt))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.scenePos()
            local_center = self.target_item.boundingRect().center()
            self.target_item.setTransformOriginPoint(local_center)
            self.center_scene = self.target_item.mapToScene(local_center)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.start_pos is not None:
            import math
            current_pos = event.scenePos()
            
            dx = current_pos.x() - self.center_scene.x()
            dy = current_pos.y() - self.center_scene.y()
            
            angle_rad = math.atan2(dy, dx)
            angle_deg = math.degrees(angle_rad)
            
            # +90 degrees so that 12 o'clock matches 0 rotation
            rotation = angle_deg + 90
            
            self.target_item.setRotation(rotation)
            self.scene_ref.update_handles()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.start_pos = None
        super().mouseReleaseEvent(event)

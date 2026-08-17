from PyQt6.QtWidgets import QGraphicsView, QApplication
from PyQt6.QtCore import Qt, pyqtSignal, QEvent, QPointF
from PyQt6.QtGui import QPainter, QMouseEvent, QWheelEvent

from core.properties import ToolType

class CanvasView(QGraphicsView):
    def __init__(self, scene, properties, parent=None):
        super().__init__(scene, parent)
        self.properties = properties
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        
        # Infinite canvas feeling
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        
        self.zoom_factor = 1.15
        
        self._is_panning = False
        self._pan_start_pos = None

    def zoom_all(self):
        rect = self.scene().itemsBoundingRect()
        if not rect.isNull() and not rect.isEmpty():
            # Add a comfortable margin
            rect.adjust(-50, -50, 50, 50)
            self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)

    def wheelEvent(self, event: QWheelEvent):
        # Zoom on Ctrl+Wheel or just Wheel
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier or True:
            delta = event.angleDelta().y()
            if delta != 0:
                import math
                factor = math.pow(self.zoom_factor, delta / 120.0)
                current_scale = self.transform().m11()
                
                # Prevent anchoring bugs by short-circuiting if we are already at limits
                if (current_scale <= 0.1001 and factor < 1.0) or (current_scale >= 19.999 and factor > 1.0):
                    return
                    
                new_scale = current_scale * factor
                
                # Limit zoom to prevent float overflow/underflow and rendering bugs
                if new_scale < 0.1:
                    factor = 0.1 / current_scale
                elif new_scale > 20.0:
                    factor = 20.0 / current_scale
                    
                if abs(factor - 1.0) > 0.001:
                    self.scale(factor, factor)
        else:
            super().wheelEvent(event)

    def mousePressEvent(self, event: QMouseEvent):
        # Start pan on Middle Button or if PAN tool is selected
        if event.button() == Qt.MouseButton.MiddleButton or self.properties.current_tool == ToolType.PAN:
            self._is_panning = True
            self._pan_start_pos = event.position().toPoint()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
            
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._is_panning and self._pan_start_pos is not None:
            delta = event.position().toPoint() - self._pan_start_pos
            
            # Pan the view
            h_bar = self.horizontalScrollBar()
            v_bar = self.verticalScrollBar()
            h_bar.setValue(h_bar.value() - delta.x())
            v_bar.setValue(v_bar.value() - delta.y())
            
            self._pan_start_pos = event.position().toPoint()
            event.accept()
            return
            
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._is_panning:
            self._is_panning = False
            self._pan_start_pos = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
            
        super().mouseReleaseEvent(event)

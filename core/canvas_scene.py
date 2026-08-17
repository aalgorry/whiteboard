from PyQt6.QtWidgets import QGraphicsScene
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPen, QBrush, QPainterPath

from core.properties import ToolType
from items.path_item import PathItem
from items.shape_items import RectItem, SquareItem, EllipseItem, CircleItem, RightTriangleItem, EquilateralTriangleItem, LineItem
from items.text_item import TextItem
from items.grid_item import GridItem
from items.resize_handle import ResizeHandle, RotateHandle

class CanvasScene(QGraphicsScene):
    def __init__(self, properties, undo_stack, parent=None):
        super().__init__(parent)
        self.properties = properties
        self.undo_stack = undo_stack
        
        # Expand scene to act infinitely initially
        self.setSceneRect(-5000, -5000, 10000, 10000)
        
        self.current_item = None
        self.drawing = False
        self.start_pos = None
        
        self.handles = []
        self.selectionChanged.connect(self._on_selection_changed)

    def _on_selection_changed(self):
        self.clear_handles()
        items = [i for i in self.selectedItems() if not isinstance(i, ResizeHandle)]
        if len(items) == 1:
            self.create_handles(items[0])

    def create_handles(self, item):
        positions = ['top_left', 'top_right', 'bottom_left', 'bottom_right']
        for pos in positions:
            handle = ResizeHandle(pos, item, self)
            handle.setZValue(999999)
            self.addItem(handle)
            self.handles.append(handle)
            
        rotate_handle = RotateHandle(item, self)
        rotate_handle.setZValue(999999)
        self.addItem(rotate_handle)
        self.handles.append(rotate_handle)

    def clear_handles(self):
        for handle in self.handles:
            if handle.scene():
                self.removeItem(handle)
        self.handles.clear()

    def update_handles(self):
        for handle in self.handles:
            handle.update_position()

    def _get_current_pen(self, inverse_scale=1.0):
        pen = QPen(self.properties.pen_color)
        pen.setWidthF(self.properties.pen_width * inverse_scale)
        pen.setStyle(self.properties.pen_style)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        return pen

    def _get_current_brush(self):
        brush = QBrush(self.properties.brush_color)
        brush.setStyle(self.properties.brush_style)
        return brush

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        if self.properties.current_tool in [ToolType.SELECT, ToolType.PAN]:
            super().mousePressEvent(event)
            return

        self.drawing = True
        self.start_pos = event.scenePos()
        pos = event.scenePos()
        tool = self.properties.current_tool

        # Calculate inverse scale from view so items visually match screen scale
        inverse_scale = 1.0
        if self.views():
            current_scale = self.views()[0].transform().m11()
            if current_scale > 0:
                inverse_scale = 1.0 / current_scale

        pen = self._get_current_pen(inverse_scale)
        brush = self._get_current_brush()

        if tool == ToolType.FREEHAND:
            path = QPainterPath()
            path.moveTo(0, 0)
            self.current_item = PathItem(path)
            self.current_item.setPos(pos)
            self.current_item.setPen(pen)
            self.current_item.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            self.addItem(self.current_item)
            
        elif tool == ToolType.LINE:
            self.current_item = LineItem(pos, pos)
            self.current_item.setPen(pen)
            self.addItem(self.current_item)
            
        elif tool == ToolType.RECTANGLE:
            self.current_item = RectItem(pos.x(), pos.y(), 0, 0)
            self.current_item.setPen(pen)
            self.current_item.setBrush(brush)
            self.addItem(self.current_item)
            
        elif tool == ToolType.SQUARE:
            self.current_item = SquareItem(pos.x(), pos.y(), 0, 0)
            self.current_item.setPen(pen)
            self.current_item.setBrush(brush)
            self.addItem(self.current_item)

        elif tool == ToolType.OVAL:
            self.current_item = EllipseItem(pos.x(), pos.y(), 0, 0)
            self.current_item.setPen(pen)
            self.current_item.setBrush(brush)
            self.addItem(self.current_item)

        elif tool == ToolType.CIRCLE:
            self.current_item = CircleItem(pos.x(), pos.y(), 0, 0)
            self.current_item.setPen(pen)
            self.current_item.setBrush(brush)
            self.addItem(self.current_item)
            
        elif tool == ToolType.RIGHT_TRIANGLE:
            self.current_item = RightTriangleItem(pos, pos)
            self.current_item.setPen(pen)
            self.current_item.setBrush(brush)
            self.addItem(self.current_item)
            
        elif tool == ToolType.EQUILATERAL_TRIANGLE:
            self.current_item = EquilateralTriangleItem(pos, pos)
            self.current_item.setPen(pen)
            self.current_item.setBrush(brush)
            self.addItem(self.current_item)

        elif tool == ToolType.TEXT:
            self.current_item = TextItem("Escribe aquí...")
            
            from PyQt6.QtGui import QFont
            scaled_font = QFont(self.properties.font)
            scaled_font.setPointSizeF(self.properties.font.pointSizeF() * inverse_scale)
            
            self.current_item.setFont(scaled_font)
            self.current_item.setDefaultTextColor(self.properties.text_color)

            # Apply text background color if not fully transparent
            if self.properties.text_bg_color.alpha() > 0:
                bg_brush = QBrush(self.properties.text_bg_color, Qt.BrushStyle.SolidPattern)
                self.current_item.set_bg_brush(bg_brush)

            self.current_item.setPos(pos)
            self.addItem(self.current_item)
            self.drawing = False
            
            # Auto-select the text and set focus
            self.clearSelection()
            self.current_item.setSelected(True)
            self.current_item.setFocus()
            
            from history.commands import AddCommand
            self.undo_stack.push(AddCommand(self, self.current_item))
            self.current_item = None
            
            if hasattr(self.parent(), 'set_tool'):
                self.parent().set_tool(ToolType.SELECT)

            
        elif tool == ToolType.GRID:
            base_w = 100 * inverse_scale
            base_h = 40 * inverse_scale
            self.current_item = GridItem(self.properties.grid_rows, self.properties.grid_cols, base_w, base_h)
            self.current_item.setPos(pos)
            self.addItem(self.current_item)
            self.drawing = False
            
            self.clearSelection()
            self.current_item.setSelected(True)
            
            from history.commands import AddCommand
            self.undo_stack.push(AddCommand(self, self.current_item))
            self.current_item = None
            
            if hasattr(self.parent(), 'set_tool'):
                self.parent().set_tool(ToolType.SELECT)

    def mouseMoveEvent(self, event):
        if not self.drawing or not self.current_item:
            super().mouseMoveEvent(event)
            if self.handles:
                self.update_handles()
            return

        pos = event.scenePos()
        tool = self.properties.current_tool

        if tool == ToolType.FREEHAND:
            path = self.current_item.path()
            local_pos = self.current_item.mapFromScene(pos)
            path.lineTo(local_pos)
            self.current_item.setPath(path)
            
        elif tool == ToolType.LINE:
            self.current_item.update_end_point(pos)
            
        elif tool in (ToolType.RECTANGLE, ToolType.SQUARE, ToolType.OVAL, ToolType.CIRCLE):
            self.current_item.update_geometry(self.start_pos, pos)
            
        elif tool in (ToolType.RIGHT_TRIANGLE, ToolType.EQUILATERAL_TRIANGLE):
            self.current_item.update_end_point(pos)

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            super().mouseReleaseEvent(event)
            return

        if self.drawing and self.current_item:
            self.drawing = False
            from history.commands import AddCommand
            self.undo_stack.push(AddCommand(self, self.current_item))
            self.current_item = None

            # FREEHAND stays active so the user can draw multiple strokes
            # without having to re-select the tool each time.
            # All other tools return to SELECT after placing a shape.
            if self.properties.current_tool != ToolType.FREEHAND:
                if hasattr(self.parent(), 'set_tool'):
                    self.parent().set_tool(ToolType.SELECT)

        super().mouseReleaseEvent(event)

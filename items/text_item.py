from PyQt6.QtWidgets import QGraphicsTextItem
from PyQt6.QtCore import Qt

class TextItem(QGraphicsTextItem):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.bg_brush = None
        self._forced_height = None
        self.setFlags(
            QGraphicsTextItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsTextItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsTextItem.GraphicsItemFlag.ItemSendsGeometryChanges |
            QGraphicsTextItem.GraphicsItemFlag.ItemIsFocusable
        )
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextEditorInteraction)
        self.setAcceptHoverEvents(True)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        if self.toPlainText() == "Escribe aquí...":
            from PyQt6.QtGui import QTextCursor
            cursor = self.textCursor()
            cursor.select(QTextCursor.SelectionType.Document)
            self.setTextCursor(cursor)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        # Optional: remove text interaction if deselected to make it easier to move
        # self.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        
    def mouseDoubleClickEvent(self, event):
        super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event):
        from PyQt6.QtCore import Qt
        from items.grid_item import GridItem
        parent = self.parentItem()
        if isinstance(parent, GridItem):
            my_rc = None
            for r in range(parent.rows):
                for c in range(parent.cols):
                    if parent.cells[r][c] is self:
                        my_rc = (r, c)
                        break
            if my_rc is not None:
                is_shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
                if is_shift:
                    # Toggle this cell; keep the grid selected
                    if my_rc in parent.selected_cells:
                        parent.selected_cells.discard(my_rc)
                    else:
                        parent.selected_cells.add(my_rc)
                    parent.setSelected(True)
                else:
                    # Clear scene selection first (may trigger itemChange → selected_cells.clear())
                    if parent.scene():
                        parent.scene().clearSelection()
                    # Now re-select the grid and set the single cell AFTER clearSelection
                    parent.setSelected(True)
                    parent.selected_cells = {my_rc}
                parent.update()
            event.accept()
            return
        super().mousePressEvent(event)

    def set_forced_height(self, h):
        self._forced_height = h
        self.prepareGeometryChange()
        
    def boundingRect(self):
        rect = super().boundingRect()
        if self._forced_height is not None and self._forced_height > rect.height():
            rect.setHeight(self._forced_height)
        return rect
        
    def shape(self):
        from PyQt6.QtGui import QPainterPath
        path = QPainterPath()
        path.addRect(self.boundingRect())
        return path

    def contains(self, point):
        return self.shape().contains(point)

    def set_bg_brush(self, brush):
        self.bg_brush = brush
        self.update()
        
    def paint(self, painter, option, widget):
        if self.bg_brush:
            painter.fillRect(self.boundingRect(), self.bg_brush)
        super().paint(painter, option, widget)

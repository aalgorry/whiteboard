from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsLineItem, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPen, QColor, QBrush

from items.text_item import TextItem

class GridLineItem(QGraphicsLineItem):
    def __init__(self, x1, y1, x2, y2, orientation, index, parent):
        super().__init__(x1, y1, x2, y2, parent)
        self.orientation = orientation  # 'horizontal' or 'vertical'
        self.index = index
        self.parent_grid = parent
        
        # Important: set accepting hover events and adjust line pen area visually if needed
        self.setAcceptHoverEvents(True)
        # Thicker pen for easier grabbing, but we will keep visual thin. We can use a thick transparent path, but simple line is ok for now.
        
        if self.orientation == 'horizontal':
            self.setCursor(Qt.CursorShape.SplitVCursor)
        else:
            self.setCursor(Qt.CursorShape.SplitHCursor)
            
        self.start_pos = None
        self.original_prev_size = 0
        self.original_next_size = 0

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.scenePos()
            if self.orientation == 'horizontal':
                self.original_prev_size = self.parent_grid.row_heights[self.index - 1]
            else:
                self.original_prev_size = self.parent_grid.col_widths[self.index - 1]
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.start_pos is not None:
            local_delta = event.pos() - event.buttonDownPos(Qt.MouseButton.LeftButton)
            if self.orientation == 'horizontal':
                dy = local_delta.y()
                new_prev = self.original_prev_size + dy
                if new_prev >= 30:
                    self.parent_grid.row_heights[self.index - 1] = new_prev
                    self.parent_grid._rebuild_layout_only()
            else:
                dx = local_delta.x()
                new_prev = self.original_prev_size + dx
                if new_prev >= 30:
                    self.parent_grid.col_widths[self.index - 1] = new_prev
                    self.parent_grid._rebuild_layout_only()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.start_pos = None
        if self.scene() and hasattr(self.scene(), '_on_selection_changed'):
             self.scene()._on_selection_changed()
        super().mouseReleaseEvent(event)


class GridItem(QGraphicsRectItem):
    def __init__(self, rows, cols, cell_width=100, cell_height=40, parent=None):
        total_width = cols * cell_width
        total_height = rows * cell_height
        super().__init__(0, 0, total_width, total_height, parent)
        
        self.setFlags(
            self.GraphicsItemFlag.ItemIsSelectable |
            self.GraphicsItemFlag.ItemIsMovable |
            self.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        
        self.rows = rows
        self.cols = cols
        
        self.col_widths = [cell_width] * cols
        self.row_heights = [cell_height] * rows
        
        self.cell_brushes = [[None for _ in range(cols)] for _ in range(rows)]
        # Set of (row, col) tuples of currently selected cells
        self.selected_cells = set()
        
        self.h_lines = []
        self.v_lines = []
        
        self._build_grid()

    def itemChange(self, change, value):
        if change == self.GraphicsItemChange.ItemSelectedHasChanged and not value:
            self.selected_cells.clear()
            self.update()
        return super().itemChange(change, value)
        
    def _build_grid(self, old_texts=None):
        self.h_lines = []
        self.v_lines = []
        
        y_offsets = [0]
        for h in self.row_heights:
            y_offsets.append(y_offsets[-1] + h)
            
        x_offsets = [0]
        for w in self.col_widths:
            x_offsets.append(x_offsets[-1] + w)
            
        total_width = x_offsets[-1]
        total_height = y_offsets[-1]
        self.setRect(0, 0, total_width, total_height)
        
        # Use a thicker transparent pen for easy grabbing, but visual pen inside
        # Wait, QGraphicsLineItem shape matches pen width. We can set a wider pen 
        # and then override paint() to draw a thin line. Or just use a 3px pen.
        pen = QPen(QColor(200, 200, 200))
        pen.setWidth(4)
        
        for r in range(1, self.rows + 1):
            y = y_offsets[r]
            line = GridLineItem(0, y, total_width, y, 'horizontal', r, self)
            line.setPen(pen)
            self.h_lines.append(line)
            
        for c in range(1, self.cols + 1):
            x = x_offsets[c]
            line = GridLineItem(x, 0, x, total_height, 'vertical', c, self)
            line.setPen(pen)
            self.v_lines.append(line)
            
        self.cells = []
        for r in range(self.rows):
            row_cells = []
            for c in range(self.cols):
                text_item = TextItem("", self)
                text_item.setPos(x_offsets[c] + 5, y_offsets[r] + 5)
                text_item.setTextWidth(self.col_widths[c] - 10)
                text_item.set_forced_height(self.row_heights[r] - 10)
                
                if old_texts and r < len(old_texts) and c < len(old_texts[r]):
                    text_item.setHtml(old_texts[r][c])
                    
                row_cells.append(text_item)
            self.cells.append(row_cells)

    def _rebuild_layout_only(self):
        y_offsets = [0]
        for h in self.row_heights:
            y_offsets.append(y_offsets[-1] + h)
            
        x_offsets = [0]
        for w in self.col_widths:
            x_offsets.append(x_offsets[-1] + w)
            
        total_width = x_offsets[-1]
        total_height = y_offsets[-1]
        self.setRect(0, 0, total_width, total_height)
        
        for i, line in enumerate(self.h_lines):
            y = y_offsets[i+1]
            line.setLine(0, y, total_width, y)
            
        for i, line in enumerate(self.v_lines):
            x = x_offsets[i+1]
            line.setLine(x, 0, x, total_height)
            
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.cells[r][c]
                cell.setPos(x_offsets[c] + 5, y_offsets[r] + 5)
                cell.setTextWidth(self.col_widths[c] - 10)
                if hasattr(cell, 'set_forced_height'):
                    cell.set_forced_height(self.row_heights[r] - 10)

    def update_dimensions(self, new_rows, new_cols):
        # Save old texts
        old_texts = []
        if hasattr(self, 'cells'):
            for r in range(self.rows):
                row_texts = []
                for c in range(self.cols):
                    row_texts.append(self.cells[r][c].toHtml())
                old_texts.append(row_texts)
                
        # Adjust cell_brushes array
        while len(self.cell_brushes) < new_rows:
            self.cell_brushes.append([None] * self.cols)
        while len(self.cell_brushes) > new_rows:
            self.cell_brushes.pop()
            
        for r in range(new_rows):
            while len(self.cell_brushes[r]) < new_cols:
                self.cell_brushes[r].append(None)
            while len(self.cell_brushes[r]) > new_cols:
                self.cell_brushes[r].pop()
                
        # Remove old lines and cells
        for item in self.childItems():
            item.setParentItem(None)
            if item.scene():
                item.scene().removeItem(item)
            
        # Adjust row_heights and col_widths arrays
        if new_rows > self.rows:
            self.row_heights.extend([40] * (new_rows - self.rows))
        else:
            self.row_heights = self.row_heights[:new_rows]
            
        if new_cols > self.cols:
            self.col_widths.extend([100] * (new_cols - self.cols))
        else:
            self.col_widths = self.col_widths[:new_cols]

        self.rows = new_rows
        self.cols = new_cols
        
        self._build_grid(old_texts)
        
        if self.scene() and self.isSelected():
            # Notify scene to update handles
            if hasattr(self.scene(), '_on_selection_changed'):
                self.scene()._on_selection_changed()

    def paint(self, painter, option, widget):
        if self.brush().style() != Qt.BrushStyle.NoBrush:
            painter.fillRect(self.rect(), self.brush())
            
        y_offsets = [0]
        for h in self.row_heights:
            y_offsets.append(y_offsets[-1] + h)
            
        x_offsets = [0]
        for w in self.col_widths:
            x_offsets.append(x_offsets[-1] + w)
            
        for r in range(self.rows):
            for c in range(self.cols):
                x = x_offsets[c]
                y = y_offsets[r]
                w = self.col_widths[c]
                h = self.row_heights[r]
                if self.cell_brushes[r][c]:
                    painter.fillRect(QRectF(x, y, w, h), self.cell_brushes[r][c])
                if (r, c) in self.selected_cells:
                    highlight = QBrush(QColor(70, 130, 255, 80))
                    painter.fillRect(QRectF(x, y, w, h), highlight)
                    
        if self.pen().style() != Qt.PenStyle.NoPen:
            painter.setPen(self.pen())
            painter.drawRect(self.rect())

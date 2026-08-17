import sys
from PyQt6.QtWidgets import QApplication, QGraphicsScene, QGraphicsView, QMainWindow
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtCore import Qt
from core.properties import CanvasProperties
from items.grid_item import GridItem
from items.text_item import TextItem

app = QApplication(sys.argv)
scene = QGraphicsScene()
view = QGraphicsView(scene)
grid = GridItem(3, 3)
scene.addItem(grid)

# Pretend we select cell 0,0
cell = grid.cells[0][0]
cell.setSelected(True)

# Now mimic _choose_brush_color
selected_items = scene.selectedItems()
grid_has_selected_cells = {}
for item in selected_items:
    if isinstance(item, TextItem) and isinstance(item.parentItem(), GridItem):
        grid_has_selected_cells[item.parentItem()] = True

print(f"grid_has_selected_cells: {grid_has_selected_cells}")

for item in selected_items:
    if hasattr(item, 'setBrush') and not isinstance(item, GridItem):
        brush = item.brush()
        brush.setColor(QColor('red'))
        brush.setStyle(Qt.BrushStyle.SolidPattern)
        item.setBrush(brush)
        
    if isinstance(item, TextItem):
        if isinstance(item.parentItem(), GridItem):
            g = item.parentItem()
            brush = QBrush(QColor('red'), Qt.BrushStyle.SolidPattern)
            for r in range(g.rows):
                for c in range(g.cols):
                    if g.cells[r][c] == item:
                        print(f"Setting brush for {r}, {c}")
                        g.cell_brushes[r][c] = brush
                        g.update()
        else:
            brush = QBrush(QColor('red'), Qt.BrushStyle.SolidPattern)
            item.set_bg_brush(brush)
            
    if isinstance(item, GridItem):
        if not grid_has_selected_cells.get(item, False):
            brush = QBrush(QColor('red'), Qt.BrushStyle.SolidPattern)
            for r in range(item.rows):
                for c in range(item.cols):
                    item.cell_brushes[r][c] = brush
            item.update()

print("cell_brushes[0][0]:", grid.cell_brushes[0][0])
print("cell_brushes[0][1]:", grid.cell_brushes[0][1])

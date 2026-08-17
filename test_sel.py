import sys
from PyQt6.QtWidgets import QApplication, QGraphicsScene, QGraphicsView
from PyQt6.QtCore import Qt
from items.grid_item import GridItem
from items.text_item import TextItem

app = QApplication(sys.argv)
scene = QGraphicsScene()
view = QGraphicsView(scene)
view.resize(500, 400)
view.show()
grid = GridItem(3, 3, 100, 40)
scene.addItem(grid)
app.processEvents()

# Select cell [0][0]
for item in scene.items():
    item.setSelected(False)
cell00 = grid.cells[0][0]
cell00.setSelected(True)
app.processEvents()

selected = scene.selectedItems()
print("=== Seleccionando celda [0,0] ===")
print(f"Items seleccionados: {len(selected)}")
for it in selected:
    parent_name = type(it.parentItem()).__name__ if it.parentItem() else 'None'
    print(f"  - {type(it).__name__}  parentItem={parent_name}")

# Show if GridItem is also selected
print(f"\nGridItem.isSelected() = {grid.isSelected()}")
print(f"cell00.isSelected() = {cell00.isSelected()}")


# Now simulate what _choose_brush_color does and check cell_brushes
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtCore import Qt

color = QColor("red")

selected_items = scene.selectedItems()
grid_has_selected_cells = {}
for item in selected_items:
    if isinstance(item, TextItem) and isinstance(item.parentItem(), GridItem):
        grid_has_selected_cells[item.parentItem()] = True

print(f"\ngrid_has_selected_cells keys count: {len(grid_has_selected_cells)}")
print(f"grid IN grid_has_selected_cells: {grid in grid_has_selected_cells}")

for item in selected_items:
    if hasattr(item, 'setBrush') and not isinstance(item, GridItem):
        brush = item.brush()
        brush.setColor(color)
        brush.setStyle(Qt.BrushStyle.SolidPattern)
        item.setBrush(brush)

    if isinstance(item, TextItem):
        if isinstance(item.parentItem(), GridItem):
            g = item.parentItem()
            brush = QBrush(color, Qt.BrushStyle.SolidPattern)
            for r in range(g.rows):
                for c in range(g.cols):
                    if g.cells[r][c] == item:
                        print(f"  Painting cell [{r}][{c}]")
                        g.cell_brushes[r][c] = brush
                        g.update()
        else:
            item.set_bg_brush(QBrush(color, Qt.BrushStyle.SolidPattern))

    if isinstance(item, GridItem):
        if not grid_has_selected_cells.get(item, False):
            print("  Painting ENTIRE GRID")

print(f"\ncell_brushes state after:")
for r in range(grid.rows):
    for c in range(grid.cols):
        b = grid.cell_brushes[r][c]
        print(f"  [{r}][{c}] = {b.color().name() if b else 'None'}")

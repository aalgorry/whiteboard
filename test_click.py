import sys
from PyQt6.QtWidgets import QApplication, QGraphicsScene, QGraphicsView
from PyQt6.QtCore import Qt, QPointF
from items.grid_item import GridItem
from items.text_item import TextItem

app = QApplication(sys.argv)
scene = QGraphicsScene()
view = QGraphicsView(scene)
grid = GridItem(3, 3)
scene.addItem(grid)

# Simulate a click on the first cell (10, 10)
view.resize(500, 500)
view.show()
app.processEvents()

# Click at scene pos (10, 10)
item = scene.itemAt(10.0, 10.0, view.transform())
print(f"Item at 10,10 is: {type(item)}")

# Click at scene pos (50, 20) (center of cell 0,0)
item2 = scene.itemAt(50.0, 20.0, view.transform())
print(f"Item at 50,20 is: {type(item2)}")


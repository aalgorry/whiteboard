from PyQt6.QtWidgets import QGraphicsPathItem
from PyQt6.QtCore import Qt

class PathItem(QGraphicsPathItem):
    def __init__(self, path, parent=None):
        super().__init__(path, parent)
        self.setFlags(
            QGraphicsPathItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsPathItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsPathItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)

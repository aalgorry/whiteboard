from PyQt6.QtGui import QUndoCommand

class AddCommand(QUndoCommand):
    def __init__(self, scene, item, description="Add Item"):
        super().__init__(description)
        self.scene = scene
        self.item = item
        self.first_time = True

    def redo(self):
        if not self.first_time:
            self.scene.addItem(self.item)
            self.scene.clearSelection()
            self.item.setSelected(True)
        self.first_time = False

    def undo(self):
        self.scene.removeItem(self.item)

class DeleteCommand(QUndoCommand):
    def __init__(self, scene, items, description="Delete Items"):
        super().__init__(description)
        self.scene = scene
        self.items = items

    def redo(self):
        for item in self.items:
            self.scene.removeItem(item)

    def undo(self):
        for item in self.items:
            self.scene.addItem(item)

class TransformCommand(QUndoCommand):
    def __init__(self, item, old_pos, new_pos, old_transform, new_transform, description="Transform Item"):
        super().__init__(description)
        self.item = item
        self.old_pos = old_pos
        self.new_pos = new_pos
        self.old_transform = old_transform
        self.new_transform = new_transform

    def redo(self):
        self.item.setPos(self.new_pos)
        self.item.setTransform(self.new_transform)

    def undo(self):
        self.item.setPos(self.old_pos)
        self.item.setTransform(self.old_transform)

from PyQt6.QtWidgets import QMainWindow, QToolBar, QColorDialog, QFontDialog, QComboBox, QSpinBox, QFileDialog, QMessageBox, QWidget, QSizePolicy, QLabel, QLabel
from PyQt6.QtGui import QActionGroup, QIcon, QUndoStack, QAction, QKeySequence, QShortcut, QBrush
from PyQt6.QtCore import Qt, QSize
import qtawesome as qta
from PyQt6.QtCore import Qt

from core.properties import CanvasProperties, ToolType
from core.canvas_scene import CanvasScene
from core.canvas_view import CanvasView
from utils import serialization

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Witeboard")
        self.resize(1200, 800)

        self.properties = CanvasProperties()
        self.undo_stack = QUndoStack(self)

        # Setup Scene and View
        self.scene = CanvasScene(self.properties, self.undo_stack, self)
        self.view = CanvasView(self.scene, self.properties, self)
        self.setCentralWidget(self.view)

        self._create_toolbars()

        self.shortcut_esc = QShortcut(QKeySequence("Esc"), self)
        self.shortcut_esc.activated.connect(self._reset_to_select)

    def _reset_to_select(self):
        self.scene.clearSelection()
        self.view.setFocus()
        for action in self.tool_group.actions():
            if action.data() == ToolType.SELECT:
                action.setChecked(True)
                self.properties.current_tool = ToolType.SELECT
                break

    def _create_toolbars(self):
        # Modern styling for the app toolbars
        self.setStyleSheet("""
            QToolBar {
                background: #2b2b2b;
                spacing: 5px;
                padding: 5px;
                border-bottom: 1px solid #1a1a1a;
            }
            QToolButton {
                border-radius: 4px;
                padding: 4px;
                color: #e0e0e0;
            }
            QToolButton:hover {
                background: #3d3d3d;
            }
            QToolButton:checked {
                background: #1976d2;
            }
            QToolButton:pressed {
                background: #115293;
            }
        """)

        # Main Draw Tools Toolbar
        self.toolbar = QToolBar("Tools")
        self.toolbar.setIconSize(QSize(22, 22))
        self.toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.LeftToolBarArea, self.toolbar)

        self.tool_group = QActionGroup(self)
        self.tool_group.setExclusive(True)

        tools = [
            ("Select", ToolType.SELECT, "mdi6.cursor-default"),
            ("Pan", ToolType.PAN, "mdi6.hand-back-right"),
            ("Freehand", ToolType.FREEHAND, "mdi6.draw-pen"),
            ("Line", ToolType.LINE, "mdi6.minus"),
            ("Rect", ToolType.RECTANGLE, "mdi6.rectangle-outline"),
            ("Square", ToolType.SQUARE, "mdi6.square-outline"),
            ("Oval", ToolType.OVAL, "mdi6.ellipse-outline"),
            ("Circle", ToolType.CIRCLE, "mdi6.circle-outline"),
            ("Right Triangle", ToolType.RIGHT_TRIANGLE, "mdi6.network-strength-outline"),
            ("Eq Triangle", ToolType.EQUILATERAL_TRIANGLE, "mdi6.triangle-outline"),
            ("Text", ToolType.TEXT, "mdi6.format-text"),
            ("Grid", ToolType.GRID, "mdi6.grid")
        ]

        for name, tool_type, icon_name in tools:
            action = QAction(qta.icon(icon_name, color='white'), name, self)
            action.setToolTip(name)
            action.setCheckable(True)
            action.setData(tool_type)
            action.triggered.connect(self._tool_selected)
            self.tool_group.addAction(action)
            self.toolbar.addAction(action)
            if tool_type == ToolType.SELECT:
                action.setChecked(True)

        # File and Properties Toolbar (Top)
        self.prop_toolbar = QToolBar("Properties")
        self.prop_toolbar.setIconSize(QSize(22, 22))
        self.prop_toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.prop_toolbar)

        # File Actions
        self.action_save = QAction(qta.icon('mdi6.content-save', color='white'), "Save", self)
        self.action_save.setShortcut("Ctrl+S")
        self.action_save.setToolTip("Save (Ctrl+S)")
        self.action_save.triggered.connect(self._save_file)
        self.prop_toolbar.addAction(self.action_save)

        self.action_load = QAction(qta.icon('mdi6.folder-open', color='white'), "Load", self)
        self.action_load.setShortcut("Ctrl+O")
        self.action_load.setToolTip("Load (Ctrl+O)")
        self.action_load.triggered.connect(self._load_file)
        self.prop_toolbar.addAction(self.action_load)

        self.action_zoom_all = QAction(qta.icon('mdi6.fullscreen', color='white'), "Zoom All", self)
        self.action_zoom_all.setToolTip("Zoom to Fit Everything")
        self.action_zoom_all.triggered.connect(self.view.zoom_all)
        self.prop_toolbar.addAction(self.action_zoom_all)

        self.prop_toolbar.addSeparator()

        self.action_bring_front = QAction(qta.icon('mdi6.arrange-bring-to-front', color='white'), "Bring to Front", self)
        self.action_bring_front.setToolTip("Bring to Front")
        self.action_bring_front.triggered.connect(self._bring_to_front)
        self.prop_toolbar.addAction(self.action_bring_front)

        self.action_bring_forward = QAction(qta.icon('mdi6.arrange-bring-forward', color='white'), "Bring Forward", self)
        self.action_bring_forward.setToolTip("Bring Forward")
        self.action_bring_forward.triggered.connect(self._bring_forward)
        self.prop_toolbar.addAction(self.action_bring_forward)

        self.action_send_backward = QAction(qta.icon('mdi6.arrange-send-backward', color='white'), "Send Backward", self)
        self.action_send_backward.setToolTip("Send Backward")
        self.action_send_backward.triggered.connect(self._send_backward)
        self.prop_toolbar.addAction(self.action_send_backward)

        self.action_send_back = QAction(qta.icon('mdi6.arrange-send-to-back', color='white'), "Send to Back", self)
        self.action_send_back.setToolTip("Send to Back")
        self.action_send_back.triggered.connect(self._send_to_back)
        self.prop_toolbar.addAction(self.action_send_back)

        self.prop_toolbar.addSeparator()

        self.action_flip_h = QAction(qta.icon('mdi6.flip-horizontal', color='white'), "Flip Horizontal", self)
        self.action_flip_h.setToolTip("Flip Horizontal")
        self.action_flip_h.triggered.connect(self._flip_horizontal)
        self.prop_toolbar.addAction(self.action_flip_h)

        self.action_flip_v = QAction(qta.icon('mdi6.flip-vertical', color='white'), "Flip Vertical", self)
        self.action_flip_v.setToolTip("Flip Vertical")
        self.action_flip_v.triggered.connect(self._flip_vertical)
        self.prop_toolbar.addAction(self.action_flip_v)

        self.prop_toolbar.addSeparator()

        # Pen Color
        self.action_pen_color = QAction(qta.icon('mdi6.palette', color='white'), "Pen Color", self)
        self.action_pen_color.setToolTip("Select Line Color")
        self.action_pen_color.triggered.connect(self._choose_pen_color)
        self.prop_toolbar.addAction(self.action_pen_color)

        # Brush Color
        self.action_brush_color = QAction(qta.icon('mdi6.format-color-fill', color='white'), "Brush Color", self)
        self.action_brush_color.setToolTip("Select Fill Color")
        self.action_brush_color.triggered.connect(self._choose_brush_color)
        self.prop_toolbar.addAction(self.action_brush_color)

        # Pen Width
        self.spin_width = QSpinBox()
        self.spin_width.setRange(1, 50)
        self.spin_width.setValue(self.properties.pen_width)
        self.spin_width.setToolTip("Line Width")
        self.spin_width.valueChanged.connect(self._width_changed)
        self.spin_width.setStyleSheet("background: white; color: black;")
        self.prop_toolbar.addWidget(self.spin_width)
        
        # Pen Style
        self.combo_style = QComboBox()
        self.combo_style.addItems(["Solid", "Dash", "Dot", "DashDot", "DashDotDot", "None"])
        self.combo_style.setToolTip("Line Style")
        self.combo_style.currentIndexChanged.connect(self._style_changed)
        self.combo_style.setStyleSheet("background: white; color: black;")
        self.prop_toolbar.addWidget(self.combo_style)

        # Grid Rows
        self.prop_toolbar.addWidget(QLabel(" Filas: "))
        self.spin_rows = QSpinBox()
        self.spin_rows.setRange(1, 20)
        self.spin_rows.setValue(self.properties.grid_rows)
        self.spin_rows.valueChanged.connect(self._rows_changed)
        self.spin_rows.setStyleSheet("background: white; color: black;")
        self.prop_toolbar.addWidget(self.spin_rows)

        # Grid Cols
        self.prop_toolbar.addWidget(QLabel(" Col: "))
        self.spin_cols = QSpinBox()
        self.spin_cols.setRange(1, 20)
        self.spin_cols.setValue(self.properties.grid_cols)
        self.spin_cols.valueChanged.connect(self._cols_changed)
        self.spin_cols.setStyleSheet("background: white; color: black;")
        self.prop_toolbar.addWidget(self.spin_cols)

        # Font
        self.action_font = QAction(qta.icon('mdi6.format-font', color='white'), "Font", self)
        self.action_font.setToolTip("Select Font")
        self.action_font.triggered.connect(self._choose_font)
        self.prop_toolbar.addAction(self.action_font)

        # Spacer to push Undo/Redo/Delete to the right
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.prop_toolbar.addWidget(spacer)

        # Undo/Redo/Delete
        self.action_undo = self.undo_stack.createUndoAction(self, "Undo")
        self.action_undo.setIcon(qta.icon('mdi6.undo', color='white'))
        self.action_undo.setShortcut("Ctrl+Z")
        self.action_undo.setToolTip("Undo (Ctrl+Z)")
        self.prop_toolbar.addAction(self.action_undo)

        self.action_redo = self.undo_stack.createRedoAction(self, "Redo")
        self.action_redo.setIcon(qta.icon('mdi6.redo', color='white'))
        self.action_redo.setShortcut("Ctrl+Y")
        self.action_redo.setToolTip("Redo (Ctrl+Y)")
        self.prop_toolbar.addAction(self.action_redo)
        
        self.prop_toolbar.addSeparator()

        self.action_delete = QAction(qta.icon('mdi6.delete', color='white'), "Delete", self)
        self.action_delete.setShortcut("Del")
        self.action_delete.setToolTip("Delete Selected (Del)")
        self.action_delete.triggered.connect(self._delete_selected)
        self.prop_toolbar.addAction(self.action_delete)

    def _tool_selected(self):
        action = self.sender()
        self.properties.current_tool = action.data()

    def set_tool(self, tool_type):
        for action in self.tool_group.actions():
            if action.data() == tool_type:
                action.setChecked(True)
                self.properties.current_tool = tool_type
                break

    def _choose_pen_color(self):
        color = QColorDialog.getColor(self.properties.pen_color, self)
        if color.isValid():
            self.properties.pen_color = color
            for item in self.scene.selectedItems():
                if hasattr(item, 'setPen'):
                    pen = item.pen()
                    pen.setColor(color)
                    item.setPen(pen)
                if hasattr(item, 'setDefaultTextColor'):
                    item.setDefaultTextColor(color)
                from items.grid_item import GridItem
                if isinstance(item, GridItem):
                    for line in item.h_lines + item.v_lines:
                        pen = line.pen()
                        pen.setColor(color)
                        line.setPen(pen)
                    for r in range(item.rows):
                        for c in range(item.cols):
                            item.cells[r][c].setDefaultTextColor(color)

    def _choose_brush_color(self):
        color = QColorDialog.getColor(self.properties.brush_color, self)
        if color.isValid():
            self.properties.brush_color = color
            self.properties.brush_style = Qt.BrushStyle.SolidPattern
            from items.text_item import TextItem
            from items.grid_item import GridItem
            
            brush = QBrush(color, Qt.BrushStyle.SolidPattern)
            applied_to_grid = False
            
            # First priority: check if any GridItem has explicitly selected cells
            for item in self.scene.selectedItems():
                if isinstance(item, GridItem) and item.selected_cells:
                    for (r, c) in item.selected_cells:
                        item.cell_brushes[r][c] = brush
                    item.update()
                    applied_to_grid = True
            
            # If no grid cells were explicitly selected, apply to non-grid items
            if not applied_to_grid:
                for item in self.scene.selectedItems():
                    if isinstance(item, GridItem):
                        # Paint whole grid only if no selected_cells
                        for r in range(item.rows):
                            for c in range(item.cols):
                                item.cell_brushes[r][c] = brush
                        item.update()
                    elif isinstance(item, TextItem):
                        item.set_bg_brush(brush)
                    elif hasattr(item, 'setBrush'):
                        b = item.brush()
                        b.setColor(color)
                        b.setStyle(Qt.BrushStyle.SolidPattern)
                        item.setBrush(b)

    def _width_changed(self, width):
        self.properties.pen_width = width
        for item in self.scene.selectedItems():
            if hasattr(item, 'setPen'):
                pen = item.pen()
                pen.setWidthF(float(width))
                item.setPen(pen)
            from items.grid_item import GridItem
            if isinstance(item, GridItem):
                for line in item.h_lines + item.v_lines:
                    pen = line.pen()
                    pen.setWidthF(float(width))
                    line.setPen(pen)

    def _style_changed(self, index):
        styles = [Qt.PenStyle.SolidLine, Qt.PenStyle.DashLine, Qt.PenStyle.DotLine, 
                  Qt.PenStyle.DashDotLine, Qt.PenStyle.DashDotDotLine, Qt.PenStyle.NoPen]
        self.properties.pen_style = styles[index]
        for item in self.scene.selectedItems():
            if hasattr(item, 'setPen'):
                pen = item.pen()
                pen.setStyle(styles[index])
                item.setPen(pen)

    def _rows_changed(self, rows):
        self.properties.grid_rows = rows
        for item in self.scene.selectedItems():
            from items.grid_item import GridItem
            grid = item
            while grid and not isinstance(grid, GridItem):
                grid = grid.parentItem()
            if isinstance(grid, GridItem):
                grid.update_dimensions(rows, self.properties.grid_cols)

    def _cols_changed(self, cols):
        self.properties.grid_cols = cols
        for item in self.scene.selectedItems():
            from items.grid_item import GridItem
            grid = item
            while grid and not isinstance(grid, GridItem):
                grid = grid.parentItem()
            if isinstance(grid, GridItem):
                grid.update_dimensions(self.properties.grid_rows, cols)

    def _bring_to_front(self):
        items = self.scene.selectedItems()
        if not items: return
        from items.resize_handle import ResizeHandle, RotateHandle
        scene_items = [i for i in self.scene.items() if not isinstance(i, (ResizeHandle, RotateHandle))]
        max_z = max([i.zValue() for i in scene_items] + [0])
        for item in items:
            item.setZValue(max_z + 1)
            
    def _send_to_back(self):
        items = self.scene.selectedItems()
        if not items: return
        from items.resize_handle import ResizeHandle, RotateHandle
        scene_items = [i for i in self.scene.items() if not isinstance(i, (ResizeHandle, RotateHandle))]
        min_z = min([i.zValue() for i in scene_items] + [0])
        for item in items:
            item.setZValue(min_z - 1)
            
    def _bring_forward(self):
        for item in self.scene.selectedItems():
            item.setZValue(item.zValue() + 0.1)

    def _send_backward(self):
        for item in self.scene.selectedItems():
            item.setZValue(item.zValue() - 0.1)

    def _flip_horizontal(self):
        from items.text_item import TextItem
        from PyQt6.QtGui import QTransform
        for item in self.scene.selectedItems():
            if isinstance(item, TextItem):
                continue
            center = item.boundingRect().center()
            flip_t = QTransform()
            flip_t.translate(center.x(), center.y())
            flip_t.scale(-1, 1)
            flip_t.translate(-center.x(), -center.y())
            item.setTransform(flip_t * item.transform())

    def _flip_vertical(self):
        from items.text_item import TextItem
        from PyQt6.QtGui import QTransform
        for item in self.scene.selectedItems():
            if isinstance(item, TextItem):
                continue
            center = item.boundingRect().center()
            flip_t = QTransform()
            flip_t.translate(center.x(), center.y())
            flip_t.scale(1, -1)
            flip_t.translate(-center.x(), -center.y())
            item.setTransform(flip_t * item.transform())

    def _choose_font(self):
        font, ok = QFontDialog.getFont(self.properties.font, self)
        if ok:
            self.properties.font = font
            
            # Update selected text items and grids
            for item in self.scene.selectedItems():
                if hasattr(item, 'setFont'):
                    item.setFont(font)
                from items.grid_item import GridItem
                if isinstance(item, GridItem):
                    for r in range(item.rows):
                        for c in range(item.cols):
                            item.cells[r][c].setFont(font)

    def _delete_selected(self):
        items = self.scene.selectedItems()
        if not items: return
        from history.commands import DeleteCommand
        self.undo_stack.push(DeleteCommand(self.scene, items))

    def _save_file(self):
        filepath, selected_filter = QFileDialog.getSaveFileName(self, "Save Whiteboard", "", "Whiteboard Files (*.whi);;JSON Files (*.json)")
        if filepath:
            if selected_filter == "JSON Files (*.json)" and not filepath.endswith('.json'):
                filepath += '.json'
            elif selected_filter == "Whiteboard Files (*.whi)" and not filepath.endswith('.whi'):
                filepath += '.whi'
            elif not filepath.endswith('.whi') and not filepath.endswith('.json'):
                filepath += '.whi'
                
            try:
                serialization.save_scene(self.scene, filepath)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save file: {str(e)}")

    def _load_file(self):
        filepath, _ = QFileDialog.getOpenFileName(self, "Open Whiteboard", "", "Whiteboard Files (*.whi);;JSON Files (*.json)")
        if filepath:
            try:
                serialization.load_scene(self.scene, filepath)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load file: {str(e)}")

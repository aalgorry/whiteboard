from dataclasses import dataclass, field
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtCore import Qt
from enum import Enum, auto

class ToolType(Enum):
    SELECT = auto()
    PAN = auto()
    FREEHAND = auto()
    LINE = auto()
    RECTANGLE = auto()
    SQUARE = auto()
    OVAL = auto()
    CIRCLE = auto()
    RIGHT_TRIANGLE = auto()
    EQUILATERAL_TRIANGLE = auto()
    TEXT = auto()
    GRID = auto()

@dataclass
class CanvasProperties:
    current_tool: ToolType = ToolType.SELECT
    
    # Pen properties (Line/Stroke)
    pen_color: QColor = field(default_factory=lambda: QColor(Qt.GlobalColor.black))
    pen_width: int = 2
    pen_style: Qt.PenStyle = Qt.PenStyle.SolidLine
    
    # Brush properties (Fill)
    brush_color: QColor = field(default_factory=lambda: QColor(Qt.GlobalColor.transparent))
    brush_style: Qt.BrushStyle = Qt.BrushStyle.NoBrush
    
    # Text properties
    font: QFont = field(default_factory=lambda: QFont("Arial", 14))
    text_color: QColor = field(default_factory=lambda: QColor(Qt.GlobalColor.black))
    text_bg_color: QColor = field(default_factory=lambda: QColor(Qt.GlobalColor.transparent))

    # Grid (Table) properties
    grid_rows: int = 3
    grid_cols: int = 3

# Global or context instance could be stored here or inside the main window

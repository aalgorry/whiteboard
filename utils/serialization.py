import json
from PyQt6.QtGui import QColor, QPen, QBrush, QFont, QPolygonF, QPainterPath
from PyQt6.QtCore import Qt, QPointF, QRectF
import items.shape_items as shapes
from items.path_item import PathItem
from items.text_item import TextItem
from items.grid_item import GridItem

def serialize_color(color: QColor):
    return {"r": color.red(), "g": color.green(), "b": color.blue(), "a": color.alpha()}

def deserialize_color(data):
    return QColor(data["r"], data["g"], data["b"], data["a"])

def serialize_pen(pen: QPen):
    return {
        "color": serialize_color(pen.color()),
        "width": pen.width(),
        "style": int(pen.style().value)
    }

def deserialize_pen(data):
    pen = QPen(deserialize_color(data["color"]))
    pen.setWidth(data["width"])
    pen.setStyle(Qt.PenStyle(data["style"]))
    return pen

def serialize_brush(brush: QBrush):
    return {
        "color": serialize_color(brush.color()),
        "style": int(brush.style().value)
    }

def deserialize_brush(data):
    brush = QBrush(deserialize_color(data["color"]))
    brush.setStyle(Qt.BrushStyle(data["style"]))
    return brush

def serialize_font(font: QFont):
    return {"family": font.family(), "pointSize": font.pointSize()}

def deserialize_font(data):
    return QFont(data["family"], data["pointSize"])

def save_scene(scene, filepath):
    items_data = []
    
    # We save items from bottom to top
    for item in reversed(scene.items()):
        data = {}
        data["pos"] = {"x": item.pos().x(), "y": item.pos().y()}
        data["rotation"] = item.rotation()
        data["scale"] = item.scale()
        
        if hasattr(item, "pen"):
            data["pen"] = serialize_pen(item.pen())
        if hasattr(item, "brush"):
            data["brush"] = serialize_brush(item.brush())
            
        if isinstance(item, PathItem):
            data["type"] = "PathItem"
            # Extract points from path
            path = item.path()
            points = []
            for i in range(path.elementCount()):
                elem = path.elementAt(i)
                points.append({"x": elem.x, "y": elem.y, "type": int(elem.type.value)})
            data["points"] = points
            
        elif isinstance(item, shapes.RectItem):
            data["type"] = "RectItem"
            rect = item.rect()
            data["rect"] = {"x": rect.x(), "y": rect.y(), "w": rect.width(), "h": rect.height()}
            
        elif isinstance(item, shapes.SquareItem):
            data["type"] = "SquareItem"
            rect = item.rect()
            data["rect"] = {"x": rect.x(), "y": rect.y(), "w": rect.width(), "h": rect.height()}

        elif isinstance(item, shapes.EllipseItem):
            data["type"] = "EllipseItem"
            rect = item.rect()
            data["rect"] = {"x": rect.x(), "y": rect.y(), "w": rect.width(), "h": rect.height()}

        elif isinstance(item, shapes.CircleItem):
            data["type"] = "CircleItem"
            rect = item.rect()
            data["rect"] = {"x": rect.x(), "y": rect.y(), "w": rect.width(), "h": rect.height()}
            
        elif isinstance(item, shapes.LineItem):
            data["type"] = "LineItem"
            line = item.line()
            data["line"] = {"x1": line.x1(), "y1": line.y1(), "x2": line.x2(), "y2": line.y2()}

        elif isinstance(item, shapes.RightTriangleItem):
            data["type"] = "RightTriangleItem"
            poly = item.polygon()
            data["points"] = [{"x": p.x(), "y": p.y()} for p in poly]

        elif isinstance(item, shapes.EquilateralTriangleItem):
            data["type"] = "EquilateralTriangleItem"
            poly = item.polygon()
            data["points"] = [{"x": p.x(), "y": p.y()} for p in poly]

        elif isinstance(item, TextItem):
            data["type"] = "TextItem"
            data["text"] = item.toHtml()
            data["font"] = serialize_font(item.font())
            data["color"] = serialize_color(item.defaultTextColor())
            if item.bg_brush:
                data["bg_brush"] = serialize_brush(item.bg_brush)

        elif isinstance(item, GridItem):
            data["type"] = "GridItem"
            data["rows"] = item.rows
            data["cols"] = item.cols
            data["row_heights"] = item.row_heights
            data["col_widths"] = item.col_widths
            # Saving grid text content
            texts = []
            brushes = []
            for r in range(item.rows):
                for c in range(item.cols):
                    texts.append(item.cells[r][c].toHtml())
                    b = item.cell_brushes[r][c]
                    brushes.append(serialize_brush(b) if b else None)
            data["texts"] = texts
            data["cell_brushes"] = brushes

        if "type" in data:
            items_data.append(data)

    with open(filepath, "w") as f:
        json.dump(items_data, f, indent=4)

def load_scene(scene, filepath):
    scene.clear()
    scene.undo_stack.clear()
    
    with open(filepath, "r") as f:
        items_data = json.load(f)

    for data in items_data:
        item = None
        t = data["type"]
        
        if t == "PathItem":
            path = QPainterPath()
            for i, p in enumerate(data["points"]):
                pt = QPointF(p["x"], p["y"])
                if i == 0:
                    path.moveTo(pt)
                else:
                    path.lineTo(pt) # simplified for save/load freehand
            item = PathItem(path)
            
        elif t in ["RectItem", "SquareItem", "EllipseItem", "CircleItem"]:
            r = data["rect"]
            if t == "RectItem": item = shapes.RectItem(r["x"], r["y"], r["w"], r["h"])
            elif t == "SquareItem": item = shapes.SquareItem(r["x"], r["y"], r["w"], r["h"])
            elif t == "EllipseItem": item = shapes.EllipseItem(r["x"], r["y"], r["w"], r["h"])
            elif t == "CircleItem": item = shapes.CircleItem(r["x"], r["y"], r["w"], r["h"])
            
        elif t == "LineItem":
            l = data["line"]
            item = shapes.LineItem(QPointF(l["x1"], l["y1"]), QPointF(l["x2"], l["y2"]))
            
        elif t in ["RightTriangleItem", "EquilateralTriangleItem"]:
            poly = QPolygonF([QPointF(p["x"], p["y"]) for p in data["points"]])
            if t == "RightTriangleItem":
                item = shapes.RightTriangleItem(poly[0], poly[2])
            else:
                # Mock initialization then set poly
                item = shapes.EquilateralTriangleItem(poly[0], poly[1])
            item.setPolygon(poly)
            
        elif t == "TextItem":
            item = TextItem("")
            item.setHtml(data["text"])
            item.setFont(deserialize_font(data["font"]))
            item.setDefaultTextColor(deserialize_color(data["color"]))
            if "bg_brush" in data:
                item.set_bg_brush(deserialize_brush(data["bg_brush"]))

        elif t == "GridItem":
            item = GridItem(data["rows"], data["cols"])
            
            if "row_heights" in data:
                item.row_heights = data["row_heights"]
            if "col_widths" in data:
                item.col_widths = data["col_widths"]
                
            if "row_heights" in data or "col_widths" in data:
                item._rebuild_layout_only()
                
            idx = 0
            has_brushes = "cell_brushes" in data
            for r in range(item.rows):
                for c in range(item.cols):
                    item.cells[r][c].setHtml(data["texts"][idx])
                    if has_brushes and data["cell_brushes"][idx]:
                        item.cell_brushes[r][c] = deserialize_brush(data["cell_brushes"][idx])
                    idx += 1

        if item:
            if "pen" in data and hasattr(item, "setPen"):
                item.setPen(deserialize_pen(data["pen"]))
            if "brush" in data and hasattr(item, "setBrush"):
                item.setBrush(deserialize_brush(data["brush"]))
                
            item.setPos(data["pos"]["x"], data["pos"]["y"])
            item.setRotation(data["rotation"])
            item.setScale(data["scale"])
            scene.addItem(item)

"""
print_dialog.py — Print preview with multi-page tiling for Whiteboard.

Scale modes
───────────
• auto  → content renders at natural size; tiles across pages automatically if needed
• shrink→ all items letterboxed to fit exactly one page (always 1 page)
• view  → current viewport fits on one page
• pct   → percentage of "natural fit": drives tile count
"""
import math

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QComboBox,
    QLabel, QPushButton, QSizePolicy,
)
from PyQt6.QtPrintSupport import (
    QPrinter, QPrintPreviewWidget, QPrintDialog, QPageSetupDialog,
)
from PyQt6.QtGui import QPainter, QPageLayout
from PyQt6.QtCore import Qt, QRectF
import qtawesome as qta


class PrintPreviewDialog(QDialog):
    """Modal print-preview dialog with live scale, orientation and multi-page support."""

    SCALE_OPTIONS = [
        ("Multipágina automática",  "auto"),   # tiles if content > 1 page
        ("1 página (reducir todo)", "shrink"), # letterbox: always 1 page
        ("Vista actual",            "view"),   # current viewport → 1 page
        ("25 %",   0.25),
        ("50 %",   0.50),
        ("75 %",   0.75),
        ("100 %",  1.00),
        ("125 %",  1.25),
        ("150 %",  1.50),
        ("200 %",  2.00),
    ]

    def __init__(self, scene, view, parent=None):
        super().__init__(parent, Qt.WindowType.Window)
        self.scene = scene
        self.view  = view
        self.setWindowTitle("Vista previa de impresión — Whiteboard")
        self.resize(960, 760)

        self.printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        self.printer.setColorMode(QPrinter.ColorMode.Color)
        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(6)
        root.setContentsMargins(8, 8, 8, 8)

        bar = QHBoxLayout()
        bar.setSpacing(8)

        bar.addWidget(QLabel("Escala:"))
        self.combo_scale = QComboBox()
        for label, _ in self.SCALE_OPTIONS:
            self.combo_scale.addItem(label)
        self.combo_scale.setFixedWidth(200)
        self.combo_scale.currentIndexChanged.connect(self._refresh)
        bar.addWidget(self.combo_scale)

        bar.addWidget(QLabel("Orientación:"))
        self.combo_orient = QComboBox()
        self.combo_orient.addItems(["Retrato ↕", "Paisaje ↔"])
        self.combo_orient.setFixedWidth(120)
        self.combo_orient.currentIndexChanged.connect(self._on_orient)
        bar.addWidget(self.combo_orient)

        btn_page = QPushButton("Configurar página…")
        btn_page.clicked.connect(self._page_setup)
        bar.addWidget(btn_page)

        bar.addSpacing(8)
        self.lbl_pages = QLabel("1 página")
        self.lbl_pages.setStyleSheet("color:#aaa; font-style:italic;")
        bar.addWidget(self.lbl_pages)

        bar.addStretch()

        bar.addWidget(QLabel("Zoom vista:"))
        self.combo_vzoom = QComboBox()
        for z in ["25 %", "50 %", "75 %", "100 %", "150 %", "Ajustar"]:
            self.combo_vzoom.addItem(z)
        self.combo_vzoom.setCurrentText("Ajustar")
        self.combo_vzoom.setFixedWidth(95)
        self.combo_vzoom.currentIndexChanged.connect(self._on_vzoom)
        bar.addWidget(self.combo_vzoom)

        bar.addSpacing(12)

        btn_print = QPushButton(qta.icon('mdi6.printer', color='white'), "  Imprimir…")
        btn_print.setStyleSheet(
            "QPushButton{background:#1976d2;color:white;border-radius:4px;"
            "padding:6px 14px;font-weight:bold;}"
            "QPushButton:hover{background:#1565c0;}"
            "QPushButton:pressed{background:#0d47a1;}"
        )
        btn_print.setShortcut("Ctrl+P")
        btn_print.clicked.connect(self._do_print)
        bar.addWidget(btn_print)

        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        bar.addWidget(btn_cancel)

        root.addLayout(bar)

        self.preview = QPrintPreviewWidget(self.printer, self)
        self.preview.paintRequested.connect(self._render)
        self.preview.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        root.addWidget(self.preview)

        self.preview.setZoomMode(QPrintPreviewWidget.ZoomMode.FitInView)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _current_mode(self):
        return self.SCALE_OPTIONS[self.combo_scale.currentIndex()][1]

    def _content_rect(self) -> QRectF:
        r = self.scene.itemsBoundingRect()
        return r if not r.isEmpty() else self.scene.sceneRect()

    def _letterbox(self, source: QRectF, page: QRectF) -> QRectF:
        """Center source aspect ratio inside page."""
        if source.isEmpty():
            return page
        scale = min(page.width() / source.width(), page.height() / source.height())
        dw, dh = source.width() * scale, source.height() * scale
        return QRectF((page.width() - dw) / 2, (page.height() - dh) / 2, dw, dh)

    def _page_grid(self):
        """Return (n_cols, n_rows, spp_x, spp_y, offset_x, offset_y) for tiling.

        For 'auto': renders content at its natural scene size and tiles as needed.
        For pct modes: eff_scale = fit_scale * pct.
        For 'shrink'/'view': always 1 page (no tiling).
        """
        mode = self._current_mode()
        if mode in ("shrink", "view"):
            return 1, 1, None, None, None, None

        content   = self._content_rect()
        page_rect = QRectF(self.printer.pageRect(QPrinter.Unit.DevicePixel))

        if page_rect.isEmpty() or content.width() == 0 or content.height() == 0:
            return 1, 1, None, None, None, None

        if mode == "auto":
            # Use scale 1.0 (1 scene-unit = 1 device-pixel).
            # If the canvas is larger than one page it will tile automatically;
            # if it is smaller than one page it is centered on that single page.
            eff_scale = 1.0
        else:
            pct = float(mode)
            fit_scale = min(page_rect.width()  / content.width(),
                            page_rect.height() / content.height())
            eff_scale = fit_scale * pct

        n_cols = max(1, math.ceil(content.width()  * eff_scale / page_rect.width()))
        n_rows = max(1, math.ceil(content.height() * eff_scale / page_rect.height()))

        spp_x = page_rect.width()  / eff_scale   # scene units per page, horizontal
        spp_y = page_rect.height() / eff_scale    # scene units per page, vertical

        # Center the content grid
        offset_x = (n_cols * spp_x - content.width())  / 2
        offset_y = (n_rows * spp_y - content.height()) / 2

        return n_cols, n_rows, spp_x, spp_y, offset_x, offset_y

    def _update_page_label(self):
        n_cols, n_rows, *_ = self._page_grid()
        total = n_cols * n_rows
        if total == 1:
            self.lbl_pages.setText("1 página")
        else:
            self.lbl_pages.setText(f"{total} páginas ({n_cols} × {n_rows})")

    # ── Slots ─────────────────────────────────────────────────────────────────

    def _refresh(self):
        self._update_page_label()
        self.preview.updatePreview()

    def _on_orient(self, index):
        layout = self.printer.pageLayout()
        o = QPageLayout.Orientation.Portrait if index == 0 else QPageLayout.Orientation.Landscape
        layout.setOrientation(o)
        self.printer.setPageLayout(layout)
        self._refresh()

    def _on_vzoom(self):
        text = self.combo_vzoom.currentText()
        if text == "Ajustar":
            self.preview.setZoomMode(QPrintPreviewWidget.ZoomMode.FitInView)
        else:
            pct = int(text.rstrip(" %"))
            self.preview.setZoomMode(QPrintPreviewWidget.ZoomMode.CustomZoom)
            self.preview.setZoomFactor(pct / 100.0)

    def _page_setup(self):
        dlg = QPageSetupDialog(self.printer, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            is_l = self.printer.pageLayout().orientation() == QPageLayout.Orientation.Landscape
            self.combo_orient.blockSignals(True)
            self.combo_orient.setCurrentIndex(1 if is_l else 0)
            self.combo_orient.blockSignals(False)
            self._refresh()

    # ── Rendering ─────────────────────────────────────────────────────────────

    def _render(self, printer: QPrinter):
        """Called by QPrintPreviewWidget for each repaint — handles multi-page."""
        content   = self._content_rect()
        page_rect = QRectF(printer.pageRect(QPrinter.Unit.DevicePixel))
        mode      = self._current_mode()

        painter = QPainter(printer)
        try:
            if mode == "shrink":
                # Letterbox: shrink everything to fit exactly 1 page
                target = self._letterbox(content, page_rect)
                self.scene.render(painter, target, content)

            elif mode == "view":
                vp_scene = self.view.mapToScene(self.view.viewport().rect()).boundingRect()
                target   = self._letterbox(vp_scene, page_rect)
                self.scene.render(painter, target, vp_scene)

            else:
                # Tiled multi-page rendering (handles both 'auto' and pct modes)
                n_cols, n_rows, spp_x, spp_y, offset_x, offset_y = self._page_grid()
                first = True
                for row in range(n_rows):
                    for col in range(n_cols):
                        if not first:
                            printer.newPage()
                        first = False

                        sx = content.x() - offset_x + col * spp_x
                        sy = content.y() - offset_y + row * spp_y
                        source = QRectF(sx, sy, spp_x, spp_y)
                        self.scene.render(painter, page_rect, source)
        finally:
            painter.end()

    def _do_print(self):
        dlg = QPrintDialog(self.printer, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._render(self.printer)
            self.accept()

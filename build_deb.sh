#!/usr/bin/env bash
# build_deb.sh — Builds a .deb installer for Witeboard
# Usage: bash build_deb.sh
# Requirements: pip, dpkg-deb

set -e

APP="whiteboard"
VERSION="1.0.0"
ARCH="amd64"
PKG_NAME="${APP}_${VERSION}_${ARCH}"
INSTALL_DIR="/opt/${APP}"

echo "=== Witeboard Packager ==="
echo "Building ${PKG_NAME}.deb ..."

# ── 0. Activate virtual environment (optional — skipped in CI) ────────────────
VENV_DIR="$(dirname "$0")/venv"
if [ -f "${VENV_DIR}/bin/activate" ]; then
    echo "[0/5] Activating venv at ${VENV_DIR}..."
    # shellcheck source=/dev/null
    source "${VENV_DIR}/bin/activate"
else
    echo "[0/5] No venv found — using system Python (CI mode)."
fi

# ── 1. Install build dependencies ─────────────────────────────────────────────
echo "[1/5] Installing build tools..."
pip install pyinstaller Pillow --quiet

# ── 2. PyInstaller build ──────────────────────────────────────────────────────
echo "[2/5] Compiling with PyInstaller..."
pyinstaller --clean --noconfirm whiteboard.spec

# ── 3. Prepare .deb directory tree ───────────────────────────────────────────
echo "[3/5] Building .deb package structure..."
rm -rf "${PKG_NAME}"
mkdir -p "${PKG_NAME}/DEBIAN"
mkdir -p "${PKG_NAME}${INSTALL_DIR}"
mkdir -p "${PKG_NAME}/usr/share/applications"
mkdir -p "${PKG_NAME}/usr/share/icons/hicolor/16x16/apps"
mkdir -p "${PKG_NAME}/usr/share/icons/hicolor/32x32/apps"
mkdir -p "${PKG_NAME}/usr/share/icons/hicolor/48x48/apps"
mkdir -p "${PKG_NAME}/usr/share/icons/hicolor/128x128/apps"
mkdir -p "${PKG_NAME}/usr/share/icons/hicolor/256x256/apps"
mkdir -p "${PKG_NAME}/usr/local/bin"

# Copy compiled app
cp -r dist/whiteboard/. "${PKG_NAME}${INSTALL_DIR}/"
chmod +x "${PKG_NAME}${INSTALL_DIR}/whiteboard"

# Copy icons to hicolor theme directories
cp assets/icons/whiteboard_16.png  "${PKG_NAME}/usr/share/icons/hicolor/16x16/apps/whiteboard.png"
cp assets/icons/whiteboard_32.png  "${PKG_NAME}/usr/share/icons/hicolor/32x32/apps/whiteboard.png"
cp assets/icons/whiteboard_48.png  "${PKG_NAME}/usr/share/icons/hicolor/48x48/apps/whiteboard.png"
cp assets/icons/whiteboard_128.png "${PKG_NAME}/usr/share/icons/hicolor/128x128/apps/whiteboard.png"
cp assets/icons/whiteboard_256.png "${PKG_NAME}/usr/share/icons/hicolor/256x256/apps/whiteboard.png"

# Symlink in /usr/local/bin so user can run 'whiteboard' from terminal
ln -sf "${INSTALL_DIR}/whiteboard" "${PKG_NAME}/usr/local/bin/whiteboard"

# ── 4. Write control files ────────────────────────────────────────────────────
echo "[4/5] Writing package metadata..."

INSTALLED_SIZE=$(du -sk "${PKG_NAME}${INSTALL_DIR}" | cut -f1)

cat > "${PKG_NAME}/DEBIAN/control" << EOF
Package: ${APP}
Version: ${VERSION}
Section: graphics
Priority: optional
Architecture: ${ARCH}
Installed-Size: ${INSTALLED_SIZE}
Maintainer: Aldo <aldo@whiteboard>
Description: Witeboard - Aplicación de dibujo vectorial
 Herramienta de dibujo vectorial con soporte para formas,
 texto, grillas, rutas a mano alzada y más.
EOF

cat > "${PKG_NAME}/usr/share/applications/whiteboard.desktop" << EOF
[Desktop Entry]
Name=Witeboard
GenericName=Drawing Application
Comment=Vector drawing and whiteboard application
Exec=${INSTALL_DIR}/whiteboard
Icon=whiteboard
Type=Application
Categories=Graphics;VectorGraphics;Office;
Keywords=draw;whiteboard;diagram;vector;
StartupNotify=true
StartupWMClass=whiteboard
EOF

# postinst: update icon cache after install
cat > "${PKG_NAME}/DEBIAN/postinst" << 'EOF'
#!/bin/sh
set -e
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f /usr/share/icons/hicolor
fi
exit 0
EOF
chmod 755 "${PKG_NAME}/DEBIAN/postinst"

# ── 5. Build the .deb ─────────────────────────────────────────────────────────
echo "[5/5] Building .deb..."
dpkg-deb --build --root-owner-group "${PKG_NAME}"

echo ""
echo "✅ Done! Package created: ${PKG_NAME}.deb"
echo ""
echo "To install on this machine:"
echo "  sudo dpkg -i ${PKG_NAME}.deb"
echo ""
echo "To install on another Ubuntu machine, copy the .deb file and run:"
echo "  sudo dpkg -i ${PKG_NAME}.deb"
echo "  (or double-click the .deb in the file manager)"

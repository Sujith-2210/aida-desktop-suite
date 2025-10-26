#!/bin/bash
# pip/PyPI installation script for AIDA Desktop Assistant Suite

set -e

echo "Installing AIDA Desktop Assistant Suite via pip..."

# Install the package
pip install aida-desktop-suite

# Create desktop entry (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    DESKTOP_DIR="$HOME/.local/share/applications"
    mkdir -p "$DESKTOP_DIR"
    
    cat > "$DESKTOP_DIR/aida.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=AIDA Desktop Assistant
Comment=AI Desktop Assistant Suite for automation and productivity
Exec=aida
Terminal=false
Categories=Utility;Office;Productivity;
StartupWMClass=AIDA
EOF
    
    update-desktop-database "$DESKTOP_DIR"
fi

echo "✅ AIDA Desktop Assistant Suite installed successfully!"
echo ""
echo "Usage: aida"
echo ""
echo "To uninstall: pip uninstall aida-desktop-suite"
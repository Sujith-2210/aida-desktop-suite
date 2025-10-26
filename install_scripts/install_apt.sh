#!/bin/bash
# APT package installation script for AIDA Desktop Assistant Suite

set -e

PACKAGE_NAME="aida-desktop-suite"
VERSION="1.0.0"
INSTALL_DIR="/opt/aida"
BIN_DIR="/usr/local/bin"
DESKTOP_DIR="/usr/share/applications"

echo "Installing AIDA Desktop Assistant Suite v${VERSION}..."

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo "This script must be run as root (use sudo)" 
   exit 1
fi

# Install system dependencies
echo "Installing system dependencies..."
apt-get update
apt-get install -y python3 python3-pip python3-venv python3-tk

# Create installation directory
echo "Creating installation directory..."
mkdir -p "${INSTALL_DIR}"
mkdir -p "${BIN_DIR}"
mkdir -p "${DESKTOP_DIR}"

# Copy application files
echo "Installing application files..."
cp -R . "${INSTALL_DIR}/"

# Create virtual environment
echo "Setting up Python environment..."
cd "${INSTALL_DIR}"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create launcher script
echo "Creating launcher script..."
cat > "${BIN_DIR}/aida" << EOF
#!/bin/bash
cd "${INSTALL_DIR}"
source venv/bin/activate
exec python main.py "\$@"
EOF

chmod +x "${BIN_DIR}/aida"

# Create desktop entry
echo "Creating desktop entry..."
cat > "${DESKTOP_DIR}/aida.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=AIDA Desktop Assistant
Comment=AI Desktop Assistant Suite for automation and productivity
Exec=${BIN_DIR}/aida
Icon=${INSTALL_DIR}/assets/icon.png
Terminal=false
Categories=Utility;Office;Productivity;
StartupWMClass=AIDA
EOF

# Update desktop database
update-desktop-database "${DESKTOP_DIR}"

# Set permissions
chown -R root:root "${INSTALL_DIR}"
chmod -R 755 "${INSTALL_DIR}"

echo "✅ AIDA Desktop Assistant Suite installed successfully!"
echo ""
echo "Usage:"
echo "  Command line: aida"
echo "  GUI: Search for 'AIDA Desktop Assistant' in your applications menu"
echo ""
echo "Configuration file: ${INSTALL_DIR}/config/aida_config.yaml"
echo "Documentation: ${INSTALL_DIR}/docs/"
#!/bin/bash
# Build script for Linux executable using PyInstaller

echo "Building AIDA for Linux..."

# Check if PyInstaller is installed
python3 -c "import PyInstaller" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "PyInstaller not found. Installing..."
    pip3 install pyinstaller
fi

# Clean previous builds
rm -rf dist build

# Create directories
mkdir -p dist build

# Run PyInstaller
echo "Running PyInstaller..."
pyinstaller --clean build_configs/pyinstaller_linux.spec

if [ $? -ne 0 ]; then
    echo "Build failed!"
    exit 1
fi

echo "Build completed successfully!"
echo "Executable location: dist/aida/aida"

# Create desktop entry
echo "Creating desktop entry..."
cat > dist/aida.desktop << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=AIDA
Comment=AI Desktop Assistant Suite
Exec=$(pwd)/dist/aida/aida
Icon=$(pwd)/assets/icon.png
Terminal=false
Categories=Utility;Office;
StartupWMClass=AIDA
EOF

# Make executable
chmod +x dist/aida/aida
chmod +x dist/aida.desktop

# Create AppImage (optional - requires appimagetool)
if command -v appimagetool &> /dev/null; then
    echo "Creating AppImage..."
    
    # Create AppDir structure
    mkdir -p dist/AIDA.AppDir/usr/bin
    mkdir -p dist/AIDA.AppDir/usr/share/applications
    mkdir -p dist/AIDA.AppDir/usr/share/icons/hicolor/256x256/apps
    
    # Copy files
    cp -r dist/aida/* dist/AIDA.AppDir/usr/bin/
    cp dist/aida.desktop dist/AIDA.AppDir/
    cp dist/aida.desktop dist/AIDA.AppDir/usr/share/applications/
    
    # Copy icon if exists
    if [ -f "assets/icon.png" ]; then
        cp assets/icon.png dist/AIDA.AppDir/usr/share/icons/hicolor/256x256/apps/aida.png
        cp assets/icon.png dist/AIDA.AppDir/aida.png
    fi
    
    # Create AppRun
    cat > dist/AIDA.AppDir/AppRun << 'EOF'
#!/bin/bash
SELF=$(readlink -f "$0")
HERE=${SELF%/*}
export PATH="${HERE}/usr/bin/:${PATH}"
cd "${HERE}/usr/bin"
exec "${HERE}/usr/bin/aida" "$@"
EOF
    chmod +x dist/AIDA.AppDir/AppRun
    
    # Build AppImage
    appimagetool dist/AIDA.AppDir dist/AIDA-x86_64.AppImage
fi

echo "Linux build process completed!"
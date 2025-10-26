#!/bin/bash
# Build script for macOS application bundle using py2app

echo "Building AIDA for macOS..."

# Check if py2app is installed
python3 -c "import py2app" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "py2app not found. Installing..."
    pip3 install py2app
fi

# Clean previous builds
rm -rf dist build

# Create directories
mkdir -p dist build

# Run py2app
echo "Running py2app..."
cd build_configs
python3 setup_macos.py py2app

if [ $? -ne 0 ]; then
    echo "Build failed!"
    exit 1
fi

cd ..

echo "Build completed successfully!"
echo "Application bundle location: build_configs/dist/AIDA.app"

# Move to main dist directory
mv build_configs/dist/AIDA.app dist/

# Create DMG (optional - requires create-dmg)
if command -v create-dmg &> /dev/null; then
    echo "Creating DMG..."
    create-dmg \
        --volname "AIDA Installer" \
        --window-pos 200 120 \
        --window-size 600 300 \
        --icon-size 100 \
        --icon "AIDA.app" 175 120 \
        --hide-extension "AIDA.app" \
        --app-drop-link 425 120 \
        "dist/AIDA-Installer.dmg" \
        "dist/"
fi

echo "macOS build process completed!"
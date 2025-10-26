# AIDA Build Configuration

This directory contains build configurations and scripts for creating distributable packages of AIDA across different platforms.

## Supported Platforms

- **Windows**: PyInstaller executable (.exe)
- **macOS**: py2app application bundle (.app) and optional DMG
- **Linux**: PyInstaller executable and optional AppImage

## Quick Start

### Universal Build (Recommended)

```bash
python build_configs/build.py
```

This script automatically detects your platform and runs the appropriate build process.

### Platform-Specific Builds

#### Windows
```cmd
build_configs\build_windows.bat
```

#### macOS
```bash
bash build_configs/build_macos.sh
```

#### Linux
```bash
bash build_configs/build_linux.sh
```

## Build Requirements

### All Platforms
- Python 3.8 or higher
- All AIDA dependencies installed (`pip install -r requirements.txt`)

### Windows
- PyInstaller (`pip install pyinstaller`)
- Optional: NSIS for installer creation

### macOS
- py2app (`pip install py2app`)
- Optional: create-dmg for DMG creation (`brew install create-dmg`)

### Linux
- PyInstaller (`pip install pyinstaller`)
- Optional: appimagetool for AppImage creation

## Build Output

### Windows
- `dist/AIDA/AIDA.exe` - Standalone executable
- `dist/AIDA/` - Directory with all dependencies
- Optional: `AIDA-Setup.exe` - NSIS installer

### macOS
- `dist/AIDA.app` - Application bundle
- Optional: `dist/AIDA-Installer.dmg` - DMG installer

### Linux
- `dist/aida/aida` - Standalone executable
- `dist/aida/` - Directory with all dependencies
- `dist/aida.desktop` - Desktop entry file
- Optional: `dist/AIDA-x86_64.AppImage` - AppImage

## Configuration Files

- `pyinstaller_windows.spec` - PyInstaller configuration for Windows
- `pyinstaller_linux.spec` - PyInstaller configuration for Linux
- `setup_macos.py` - py2app configuration for macOS
- `build.py` - Universal build script

## Customization

### Adding Files
To include additional files in the build, modify the `datas` section in the respective configuration files.

### Excluding Modules
To reduce build size, add unwanted modules to the `excludes` list in the configuration files.

### Icons
Place platform-specific icons in the `assets/` directory:
- `assets/icon.ico` - Windows icon
- `assets/icon.icns` - macOS icon
- `assets/icon.png` - Linux icon

## Troubleshooting

### Common Issues

1. **Missing modules**: Add them to `hiddenimports` in the spec files
2. **Large build size**: Add unnecessary modules to `excludes`
3. **Runtime errors**: Test with `console=True` in the spec files for debugging

### Platform-Specific Issues

#### Windows
- Antivirus software may flag the executable as suspicious
- Use `--debug` flag with PyInstaller for troubleshooting

#### macOS
- Code signing may be required for distribution
- Gatekeeper may prevent unsigned apps from running

#### Linux
- Different distributions may have different library requirements
- AppImage provides better compatibility across distributions

## Distribution

### Windows
- Distribute the entire `dist/AIDA/` directory or use the NSIS installer
- Consider code signing for trusted distribution

### macOS
- Distribute the `.app` bundle or DMG file
- Consider notarization for App Store distribution

### Linux
- Distribute the executable directory or AppImage
- Include the `.desktop` file for desktop integration

## Build Automation

For CI/CD pipelines, use the universal build script:

```yaml
# Example GitHub Actions step
- name: Build AIDA
  run: python build_configs/build.py
```

## Support

For build issues, check:
1. Python and dependency versions
2. Platform-specific requirements
3. Build logs for specific error messages
4. PyInstaller/py2app documentation for advanced configuration
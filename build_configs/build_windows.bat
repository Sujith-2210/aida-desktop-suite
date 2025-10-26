@echo off
REM Build script for Windows executable using PyInstaller

echo Building AIDA for Windows...

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
)

REM Clean previous builds
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"

REM Create directories
mkdir dist 2>nul
mkdir build 2>nul

REM Run PyInstaller
echo Running PyInstaller...
pyinstaller --clean build_configs\pyinstaller_windows.spec

if errorlevel 1 (
    echo Build failed!
    pause
    exit /b 1
)

echo Build completed successfully!
echo Executable location: dist\AIDA\AIDA.exe

REM Create installer (optional - requires NSIS)
if exist "C:\Program Files (x86)\NSIS\makensis.exe" (
    echo Creating installer...
    "C:\Program Files (x86)\NSIS\makensis.exe" build_configs\installer_windows.nsi
)

pause
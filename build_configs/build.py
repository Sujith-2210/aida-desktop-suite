#!/usr/bin/env python3
"""
Universal build script that detects platform and runs appropriate build process.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def get_platform():
    """Detect the current platform."""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "macos"
    elif system == "linux":
        return "linux"
    else:
        return "unknown"

def run_command(command, shell=False):
    """Run a command and return success status."""
    try:
        result = subprocess.run(command, shell=shell, check=True, 
                              capture_output=True, text=True)
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def install_dependencies():
    """Install build dependencies based on platform."""
    current_platform = get_platform()
    
    print("Installing build dependencies...")
    
    if current_platform == "windows":
        # Install PyInstaller
        return run_command([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    elif current_platform == "macos":
        # Install py2app
        return run_command([sys.executable, "-m", "pip", "install", "py2app"])
    
    elif current_platform == "linux":
        # Install PyInstaller
        return run_command([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    return False

def build_application():
    """Build the application for the current platform."""
    current_platform = get_platform()
    project_root = Path(__file__).parent.parent
    
    print(f"Building AIDA for {current_platform}...")
    
    # Change to project root
    os.chdir(project_root)
    
    if current_platform == "windows":
        # Run Windows build
        build_script = project_root / "build_configs" / "build_windows.bat"
        return run_command([str(build_script)], shell=True)
    
    elif current_platform == "macos":
        # Run macOS build
        build_script = project_root / "build_configs" / "build_macos.sh"
        return run_command(["bash", str(build_script)])
    
    elif current_platform == "linux":
        # Run Linux build
        build_script = project_root / "build_configs" / "build_linux.sh"
        return run_command(["bash", str(build_script)])
    
    else:
        print(f"Unsupported platform: {current_platform}")
        return False

def main():
    """Main build process."""
    print("AIDA Universal Build Script")
    print("=" * 30)
    
    current_platform = get_platform()
    print(f"Detected platform: {current_platform}")
    
    if current_platform == "unknown":
        print("Error: Unsupported platform")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("Error: Failed to install build dependencies")
        sys.exit(1)
    
    # Build application
    if not build_application():
        print("Error: Build failed")
        sys.exit(1)
    
    print("\nBuild completed successfully!")
    print(f"Check the 'dist' directory for the built application.")

if __name__ == "__main__":
    main()
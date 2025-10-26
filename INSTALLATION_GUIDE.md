# 🚀 AIDA Desktop Assistant Suite - Installation Guide

Complete guide for installing AIDA at the OS level across all platforms.

## 📋 Quick Installation

### One-Command Install (Recommended)
```bash
# Universal build and install
python build_configs/build.py && sudo python install_scripts/install_system.py
```

---

## 🎯 Installation Methods by Platform

### 🍎 macOS Installation

#### Method 1: Application Bundle (GUI App)
```bash
# Build the .app bundle
bash build_configs/build_macos.sh

# Install to Applications folder
sudo cp -R dist/AIDA.app /Applications/

# Launch from Spotlight or Applications folder
open -a AIDA
```

#### Method 2: Homebrew (Package Manager)
```bash
# Add custom tap (replace with your repository)
brew tap your-username/aida
brew install aida

# Or install from local formula
brew install --build-from-source install_scripts/install_homebrew.rb
```

#### Method 3: Command Line Access
```bash
# Add to PATH for command line access
echo 'export PATH="/Applications/AIDA.app/Contents/MacOS:$PATH"' >> ~/.zshrc
echo 'alias aida="/Applications/AIDA.app/Contents/MacOS/AIDA"' >> ~/.zshrc
source ~/.zshrc

# Now you can run: aida
```

### 🐧 Linux Installation

#### Method 1: System-wide Installation (Recommended)
```bash
# Build executable
bash build_configs/build_linux.sh

# Install system-wide
sudo bash install_scripts/install_apt.sh

# Launch from applications menu or command line
aida
```

#### Method 2: User Installation (No sudo required)
```bash
# Build executable
bash build_configs/build_linux.sh

# Install to user directory
mkdir -p ~/.local/bin ~/.local/share/applications
cp -R dist/aida ~/.local/aida
ln -sf ~/.local/aida/aida ~/.local/bin/aida
cp dist/aida.desktop ~/.local/share/applications/

# Add to PATH if not already
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

#### Method 3: AppImage (Portable)
```bash
# Build AppImage
bash build_configs/build_linux.sh

# Make executable
chmod +x dist/AIDA-x86_64.AppImage

# Run directly
./dist/AIDA-x86_64.AppImage

# Or install system-wide
sudo cp dist/AIDA-x86_64.AppImage /usr/local/bin/aida
```

#### Method 4: Package Managers

**Ubuntu/Debian (APT):**
```bash
# Create .deb package (requires dpkg-deb)
sudo bash install_scripts/create_deb.sh
sudo dpkg -i dist/aida_1.0.0_amd64.deb
```

**Arch Linux (AUR):**
```bash
# Install from AUR (if published)
yay -S aida-desktop-suite
```

**Flatpak:**
```bash
# Install from Flathub (if published)
flatpak install flathub com.aida.DesktopSuite
```

### 🪟 Windows Installation

#### Method 1: Installer (Recommended)
```cmd
REM Build with NSIS installer
build_configs\build_windows.bat

REM Run installer
dist\AIDA-Setup.exe
```

#### Method 2: Portable Installation
```cmd
REM Build executable
build_configs\build_windows.bat

REM Copy to desired location
xcopy /E /I "dist\AIDA" "C:\Program Files\AIDA"

REM Add to PATH (run as administrator)
setx /M PATH "%PATH%;C:\Program Files\AIDA"
```

#### Method 3: Chocolatey (Package Manager)
```cmd
REM Install Chocolatey first: https://chocolatey.org/install

REM Install AIDA (if published to Chocolatey)
choco install aida-desktop-suite
```

#### Method 4: Scoop (Package Manager)
```cmd
REM Install Scoop first: https://scoop.sh/

REM Add bucket and install (if published)
scoop bucket add extras
scoop install aida-desktop-suite
```

---

## 🔧 Advanced Installation Options

### Docker Installation
```bash
# Build Docker image
docker build -t aida-desktop-suite .

# Run with GUI support (Linux)
docker run -it --rm \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v $HOME/.aida:/root/.aida \
  aida-desktop-suite

# Run with GUI support (macOS)
# Install XQuartz first: https://www.xquartz.org/
docker run -it --rm \
  -e DISPLAY=host.docker.internal:0 \
  -v $HOME/.aida:/root/.aida \
  aida-desktop-suite
```

### Python pip Installation
```bash
# Install from PyPI (if published)
pip install aida-desktop-suite

# Or install from source
pip install git+https://github.com/Sujith-2210/aida-desktop-suite.git

# Run
aida
```

### Development Installation
```bash
# Clone repository
git clone https://github.com/Sujith-2210/aida-desktop-suite.git
cd aida-desktop-suite

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Install in development mode
pip install -e .

# Run
python main.py
```

---

## 🚀 System Service Installation

### Linux Systemd Service
```bash
# Create service file
sudo tee /etc/systemd/system/aida.service << EOF
[Unit]
Description=AIDA Desktop Assistant
After=network.target graphical-session.target

[Service]
Type=simple
User=$USER
Environment=DISPLAY=:0
ExecStart=/usr/local/bin/aida --daemon
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable aida
sudo systemctl start aida
```

### macOS LaunchAgent
```bash
# Create plist file
sudo tee /Library/LaunchAgents/com.aida.desktop-assistant.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.aida.desktop-assistant</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Applications/AIDA.app/Contents/MacOS/AIDA</string>
        <string>--daemon</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
EOF

# Load service
sudo launchctl load /Library/LaunchAgents/com.aida.desktop-assistant.plist
```

### Windows Service
```cmd
REM Install as Windows service (requires NSSM or similar)
REM Download NSSM: https://nssm.cc/download

nssm install AIDA "C:\Program Files\AIDA\AIDA.exe"
nssm set AIDA Parameters "--daemon"
nssm set AIDA DisplayName "AIDA Desktop Assistant"
nssm set AIDA Description "AI Desktop Assistant Suite"
nssm start AIDA
```

---

## 🔍 Verification

### Test Installation
```bash
# Check if AIDA is accessible
aida --version

# Test GUI launch
aida --gui

# Test specific agents
aida --agent desktop-automation
aida --agent knowledge-base
aida --agent email-sorting
```

### Check System Integration
```bash
# Linux: Check desktop entry
ls ~/.local/share/applications/aida.desktop
# or
ls /usr/share/applications/aida.desktop

# macOS: Check Applications folder
ls /Applications/AIDA.app

# Windows: Check Start Menu
# Search for "AIDA" in Start Menu
```

---

## 🛠️ Troubleshooting

### Common Issues

#### Permission Denied
```bash
# Linux/macOS: Fix permissions
sudo chmod +x /usr/local/bin/aida

# Windows: Run as administrator
```

#### Missing Dependencies
```bash
# Install Python dependencies
pip install -r requirements.txt

# Linux: Install system packages
sudo apt install python3-tk  # Ubuntu/Debian
sudo yum install tkinter      # CentOS/RHEL
```

#### GUI Not Starting
```bash
# Linux: Install GUI libraries
sudo apt install python3-tk

# macOS: Install XCode command line tools
xcode-select --install

# Windows: Ensure Visual C++ Redistributable is installed
```

#### Path Issues
```bash
# Add to PATH manually
export PATH="/path/to/aida:$PATH"  # Linux/macOS
set PATH=%PATH%;C:\path\to\aida    # Windows
```

---

## 📦 Uninstallation

### Remove AIDA
```bash
# Linux system-wide
sudo rm -rf /opt/aida
sudo rm /usr/local/bin/aida
sudo rm /usr/share/applications/aida.desktop

# Linux user installation
rm -rf ~/.local/aida
rm ~/.local/bin/aida
rm ~/.local/share/applications/aida.desktop

# macOS
sudo rm -rf /Applications/AIDA.app
rm ~/.zshrc  # Remove alias lines

# Windows
# Use "Add or Remove Programs" if installed via installer
# Or manually delete from Program Files
```

### Remove Configuration
```bash
# Remove user data (optional)
rm -rf ~/.aida  # Linux/macOS
rmdir /s %USERPROFILE%\.aida  # Windows
```

---

## 🎯 Next Steps

After installation:

1. **Configure AIDA**: Edit `config/aida_config.yaml`
2. **Set up demo data**: Run `python demo_data/setup_demo_data.py`
3. **Read documentation**: Check `docs/user_manual.md`
4. **Join community**: Visit project repository for support

---

## 📞 Support

- **Documentation**: `docs/` directory
- **Issues**: GitHub Issues
- **Community**: Project discussions
- **Email**: contact@aida-project.com

---

*AIDA Desktop Assistant Suite - Intelligence at your fingertips, privacy in your hands.*
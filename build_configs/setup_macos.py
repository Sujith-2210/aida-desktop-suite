"""
py2app setup script for macOS application bundle.
"""

from setuptools import setup
from pathlib import Path
import sys
import os

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Application metadata
APP_NAME = 'AIDA'
APP_VERSION = '1.0.0'
MAIN_SCRIPT = str(project_root / 'main.py')

# Data files to include
DATA_FILES = [
    ('config', [str(project_root / 'config' / 'aida_config.yaml')]),
    ('data/models', []),  # Empty directory for models
]

# Options for py2app
OPTIONS = {
    'py2app': {
        'argv_emulation': False,
        'iconfile': str(project_root / 'assets' / 'icon.icns') if (project_root / 'assets' / 'icon.icns').exists() else None,
        'plist': {
            'CFBundleName': APP_NAME,
            'CFBundleDisplayName': 'AIDA Desktop Assistant',
            'CFBundleGetInfoString': 'AI Desktop Assistant Suite',
            'CFBundleIdentifier': 'com.aida.desktop-assistant',
            'CFBundleVersion': APP_VERSION,
            'CFBundleShortVersionString': APP_VERSION,
            'NSHumanReadableCopyright': 'Copyright © 2024 AIDA Project',
            'NSHighResolutionCapable': True,
            'LSMinimumSystemVersion': '10.12',  # macOS Sierra
            'NSRequiresAquaSystemAppearance': False,  # Support dark mode
        },
        'packages': [
            'aida',
            'sklearn',
            'numpy',
            'scipy',
            'joblib',
            'email',
            'sqlite3',
            'tkinter',
        ],
        'includes': [
            'tkinter',
            'tkinter.ttk',
            'sqlite3',
            'sklearn.naive_bayes',
            'sklearn.feature_extraction.text',
            'numpy',
            'scipy.sparse',
            'joblib',
            'email.parser',
            'email.mime.text',
            'pathlib',
            'platform',
            'tempfile',
            'shutil',
            'json',
            'yaml',
            'logging',
            'threading',
            'queue',
            'datetime',
            'dataclasses',
            'enum',
            'typing',
        ],
        'excludes': [
            'matplotlib',
            'PIL',
            'PyQt5',
            'PyQt6',
            'PySide2',
            'PySide6',
            'wx',
            'IPython',
            'jupyter',
            'notebook',
        ],
        'resources': [],
        'frameworks': [],
        'no_chdir': True,
        'site_packages': True,
        'strip': True,
        'optimize': 2,
    }
}

setup(
    name=APP_NAME,
    version=APP_VERSION,
    description='AI Desktop Assistant Suite',
    author='AIDA Project',
    app=[MAIN_SCRIPT],
    data_files=DATA_FILES,
    options=OPTIONS,
    setup_requires=['py2app'],
    install_requires=[
        'scikit-learn>=1.0.0',
        'numpy>=1.20.0',
        'scipy>=1.7.0',
        'joblib>=1.0.0',
        'PyYAML>=5.4.0',
    ],
)
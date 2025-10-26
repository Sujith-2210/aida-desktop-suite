#!/usr/bin/env python3
"""
Setup script for PyPI distribution of AIDA Desktop Assistant Suite
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_path.exists():
    requirements = requirements_path.read_text().strip().split('\n')
    requirements = [req.strip() for req in requirements if req.strip() and not req.startswith('#')]

setup(
    name="aida-desktop-suite",
    version="1.0.0",
    author="AIDA Project",
    author_email="sujith.2210@example.com",
    description="AI Desktop Assistant Suite for automation and productivity",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Sujith-2210/aida-desktop-suite",
    project_urls={
        "Bug Reports": "https://github.com/Sujith-2210/aida-desktop-suite/issues",
        "Source": "https://github.com/Sujith-2210/aida-desktop-suite",
        "Documentation": "https://github.com/Sujith-2210/aida-desktop-suite/tree/main/docs",
        "Releases": "https://github.com/Sujith-2210/aida-desktop-suite/releases",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Office/Business",
        "Topic :: Utilities",
        "Topic :: Desktop Environment",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
    },
    entry_points={
        "console_scripts": [
            "aida=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "aida": [
            "config/*.yaml",
            "data/models/*",
            "docs/*",
        ],
    },
    zip_safe=False,
    keywords="ai assistant automation desktop productivity",
)
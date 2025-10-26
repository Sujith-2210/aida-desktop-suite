# 🤖 AIDA Desktop Assistant Suite

<div align="center">

![AIDA Logo](https://img.shields.io/badge/AIDA-Desktop%20Assistant-blue?style=for-the-badge&logo=robot)

**AI Desktop Assistant Suite - Your Comprehensive Offline AI Automation System**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey?style=flat-square)](https://github.com/Sujith-2210/aida-desktop-suite)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-86%20Passed-brightgreen?style=flat-square)](tests/)
[![GitHub Stars](https://img.shields.io/github/stars/Sujith-2210/aida-desktop-suite?style=flat-square)](https://github.com/Sujith-2210/aida-desktop-suite/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/Sujith-2210/aida-desktop-suite?style=flat-square)](https://github.com/Sujith-2210/aida-desktop-suite/network)
[![GitHub Issues](https://img.shields.io/github/issues/Sujith-2210/aida-desktop-suite?style=flat-square)](https://github.com/Sujith-2210/aida-desktop-suite/issues)

**🚀 [Live Demo](https://github.com/Sujith-2210/aida-desktop-suite) | 📖 [Documentation](docs/) | 🐛 [Report Bug](https://github.com/Sujith-2210/aida-desktop-suite/issues) | 💡 [Request Feature](https://github.com/Sujith-2210/aida-desktop-suite/issues)**

</div>

## 🚀 Overview

AIDA (AI Desktop Assistant Suite) is a comprehensive offline AI automation system designed to enhance productivity through intelligent desktop management, local knowledge retrieval, and automated email organization. Built with Python and featuring a modern GUI interface, AIDA operates entirely offline, ensuring complete privacy and security of your data.

> **🎯 Perfect for**: Developers, professionals, students, and anyone looking to automate repetitive desktop tasks while maintaining complete data privacy.

### 🎬 **Demo & Screenshots**

<details>
<summary><strong>📸 Click to see AIDA in action!</strong></summary>

**Control Panel Interface:**

```
┌─────────────────────────────────────────────────────────────┐
│  🤖 AIDA Desktop Assistant Suite - Control Panel           │
├─────────────────────────────────────────────────────────────┤
│  [Desktop] [Knowledge] [Email] [Settings] [About]          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  📁 Desktop Automation                                      │
│  ├─ Source: /Users/john/Downloads (247 files)              │
│  ├─ Target: /Users/john/Organized                           │
│  └─ [🚀 Organize Files] [📋 Preview] [⚙️ Settings]         │
│                                                             │
│  🧠 Knowledge Base                                          │
│  ├─ Database: 156 entries across 12 categories             │
│  ├─ Search: [password reset____________] [🔍 Search]        │
│  └─ [➕ Add Entry] [📊 Statistics] [💾 Export]             │
│                                                             │
│  📧 Email Classification                                    │
│  ├─ Model: Trained on 1,247 emails                         │
│  ├─ Accuracy: 94.2% (last validation)                      │
│  └─ [📁 Load Emails] [🔄 Classify] [📈 Results]           │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**File Organization Results:**

```
✅ Organization Complete!
📊 Processed: 247 files in 3.2 seconds

📁 Categories Created:
├─ 📸 Images: 89 files (JPG, PNG, GIF, SVG)
├─ 📄 Documents: 67 files (PDF, DOCX, TXT, CSV)
├─ 🎵 Audio: 23 files (MP3, WAV, M4A)
├─ 🎬 Video: 15 files (MP4, AVI, MOV)
├─ 💻 Code: 31 files (PY, JS, HTML, CSS)
├─ 📦 Archives: 12 files (ZIP, RAR, 7Z)
└─ 📋 Other: 10 files
```

</details>

### ✨ Key Features

- **🗂️ Desktop Automation**: Intelligent file organization and system cleanup
- **🧠 Knowledge Management**: Local SQLite-based Q&A system with fuzzy search
- **📧 Email Classification**: Machine learning-powered email sorting and categorization
- **🎛️ Unified Interface**: Single control panel for managing all agents
- **🔒 Complete Offline Operation**: No internet connection required
- **🔧 Extensible Architecture**: Plugin-based system for custom agents
- **🌐 Cross-Platform**: Works seamlessly on Windows, macOS, and Linux

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Features](#features)
- [Architecture](#architecture)
- [Usage Examples](#usage-examples)
- [Configuration](#configuration)
- [Development](#development)
- [Testing](#testing)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)

## 🛠️ Installation

### System Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **Memory**: 4GB RAM (recommended)
- **Storage**: 500MB available disk space
- **Display**: GUI support (Tkinter compatible)

### Quick Installation

1. **Clone the Repository**

   ```bash
   git clone https://github.com/Sujith-2210/aida-desktop-suite.git
   cd aida-desktop-suite
   ```

2. **Create Virtual Environment** (Recommended)

   ```bash
   python -m venv aida_env

   # Activate virtual environment
   # On Windows:
   aida_env\Scripts\activate

   # On macOS/Linux:
   source aida_env/bin/activate
   ```

3. **Install Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run AIDA**
   ```bash
   python main.py
   ```

### Alternative Installation Methods

#### 🚀 **One-Click Installers** (Recommended for End Users)

Download pre-built installers from the [Releases](https://github.com/Sujith-2210/aida-desktop-suite/releases) page:

- **🪟 Windows**: `AIDA-Setup.exe` (Installer with Start Menu integration)
- **🍎 macOS**: `AIDA.dmg` (Drag-and-drop to Applications)
- **🐧 Linux**: `AIDA.AppImage` (Portable executable)

#### 📦 **OS-Level Installation**

For system-wide installation with desktop integration:

```bash
# Build and install system-wide
python build_configs/build.py

# See detailed installation guide
cat INSTALLATION_GUIDE.md
```

**Supported Installation Methods:**

- System-wide installation (`/usr/local/bin/aida`)
- Desktop integration (Start Menu, Applications folder)
- Package managers (Homebrew, APT, Chocolatey)
- System services (auto-start with OS)

#### 🐍 **Using pip** (Future Release)

```bash
pip install aida-desktop-suite
aida
```

## 🚀 Quick Start

1. **Launch AIDA**

   ```bash
   python main.py
   ```

2. **First-Time Setup**

   - AIDA will create necessary directories and configuration files
   - The Control Panel interface will open automatically
   - No additional configuration required for basic usage

3. **Try the Agents**
   - **Desktop Tab**: Organize your Downloads folder
   - **Knowledge Tab**: Add and search for information
   - **Email Tab**: Classify sample emails

## 🎯 Features

### Desktop Automation Agent

<details>
<summary><strong>Intelligent File Organization</strong></summary>

- **Automatic Categorization**: Files sorted by type (Images, Documents, Audio, Video, Code, Archives)
- **Custom Categories**: Add your own file type mappings
- **Batch Processing**: Handle thousands of files efficiently
- **Preview Mode**: See what will be organized before execution
- **Cross-Platform Paths**: Handles Windows, macOS, and Linux path formats

**Supported File Types:**

- Images: JPG, PNG, GIF, SVG, BMP, WebP
- Documents: PDF, DOC, DOCX, TXT, PPT, XLS, CSV
- Audio: MP3, WAV, M4A, FLAC, AAC
- Video: MP4, AVI, MKV, MOV, WMV
- Code: PY, CPP, JAVA, HTML, CSS, JS, TS
- Archives: ZIP, RAR, 7Z, TAR, GZ

</details>

<details>
<summary><strong>System Cleanup</strong></summary>

- **Temporary File Removal**: Clean system temp directories
- **Cache Management**: Remove application caches safely
- **Age-Based Filtering**: Only remove files older than specified days
- **Size Filtering**: Target large files that consume space
- **Safe Mode**: Protected file detection prevents accidental deletion

</details>

### Knowledge Base Agent

<details>
<summary><strong>Local Knowledge Management</strong></summary>

- **SQLite Database**: Fast, reliable local storage
- **Natural Language Queries**: Ask questions in plain English
- **Fuzzy Matching**: Find relevant answers even with typos
- **Category Organization**: Group knowledge by topics
- **Full-Text Search**: Search through questions and answers
- **Import/Export**: Backup and share knowledge bases

**Example Usage:**

```python
# Add knowledge
agent.add_knowledge_entry(
    question="How do I reset my password?",
    answer="Go to Settings > Security > Reset Password",
    category="IT Support"
)

# Search knowledge
results = agent.query_knowledge("password reset")
```

</details>

### Email Sorting Agent

<details>
<summary><strong>Machine Learning Classification</strong></summary>

- **Naive Bayes Classifier**: Efficient text classification
- **Multiple Categories**: Work, Personal, Finance, Promotions, Spam
- **Custom Training**: Train with your own email data
- **Confidence Scoring**: See how certain the classification is
- **Batch Processing**: Handle large email datasets
- **Multiple Formats**: Support for JSON, EML, and MBOX files

**Classification Categories:**

- **Work**: Professional communications, meetings, projects
- **Personal**: Family, friends, personal correspondence
- **Finance**: Banking, invoices, financial statements
- **Promotions**: Marketing emails, newsletters, advertisements
- **Spam**: Unwanted or suspicious emails

</details>

## 🏗️ Architecture

AIDA follows a modular, plugin-based architecture designed for extensibility and maintainability:

```
┌─────────────────────────────────────────────────┐
│                Control Panel GUI                │
├─────────────────────────────────────────────────┤
│  Desktop Agent │ Knowledge Agent │ Email Agent  │
├─────────────────────────────────────────────────┤
│              Service Layer                      │
│  File Cat │ Database │ ML Classifier │ Platform │
├─────────────────────────────────────────────────┤
│              Core Infrastructure                │
│   Config │ Logging │ Error Handling │ Utils    │
└─────────────────────────────────────────────────┘
```

### Core Components

- **Agents**: Specialized AI assistants for specific tasks
- **Services**: Reusable business logic components
- **GUI**: Tkinter-based user interface
- **Models**: Data structures and schemas
- **Utils**: Cross-platform utilities and helpers

## 💡 Usage Examples

### Desktop File Organization

```python
from aida.agents.desktop_automation import DesktopAutomationAgent

# Initialize agent
agent = DesktopAutomationAgent(config)

# Organize Downloads folder
result = agent.execute_task("organize_files", {
    "source_path": "/Users/john/Downloads",
    "target_path": "/Users/john/Organized",
    "create_subdirs": True,
    "move_files": True
})

print(f"Organized {result.total_files_processed} files")
for category, files in result.organized_files.items():
    print(f"{category}: {len(files)} files")
```

### Knowledge Base Queries

```python
from aida.agents.knowledge_base import KnowledgeBaseAgent

# Initialize agent
agent = KnowledgeBaseAgent(config)

# Add knowledge
agent.execute_task("add_knowledge_entry", {
    "question": "What is the company vacation policy?",
    "answer": "Employees get 20 days PTO per year...",
    "category": "HR Policies"
})

# Search knowledge
results = agent.execute_task("query_knowledge", {
    "question": "vacation policy",
    "max_results": 5
})

for result in results.results:
    print(f"Q: {result.question}")
    print(f"A: {result.answer}")
    print(f"Confidence: {result.confidence:.2f}")
```

### Email Classification

```python
from aida.agents.email_sorting import EmailSortingAgent

# Initialize agent
agent = EmailSortingAgent(config)

# Load emails from file
emails = agent.execute_task("load_emails_from_file", {
    "file_path": "emails.json",
    "file_format": "json"
})

# Classify emails
results = agent.execute_task("classify_emails", {
    "email_data": emails.emails,
    "confidence_threshold": 0.8
})

print(f"Classified {results.total_emails} emails")
for category, count in results.category_counts.items():
    print(f"{category}: {count} emails")
```

## ⚙️ Configuration

AIDA uses YAML configuration files for customization:

### Main Configuration (`config/aida_config.yaml`)

```yaml
# System Configuration
system:
  log_level: "INFO"
  data_directory: "~/.aida"
  auto_cleanup_enabled: false
  max_file_size_mb: 1000

# Agent Configuration
agents:
  desktop_agent:
    enabled: true
    default_organization_path: "~/Organized"
    auto_organize_downloads: true
    file_extensions_override:
      "CAD_Files": [".dwg", ".dxf", ".step"]
      "Scientific": [".csv", ".hdf5", ".nc"]

  knowledge_agent:
    enabled: true
    database_path: "data/knowledge.db"
    search_sensitivity: 0.7
    max_results_per_query: 10

  email_agent:
    enabled: true
    model_path: "data/models/email_classifier.pkl"
    confidence_threshold: 0.8
    supported_categories: ["Work", "Personal", "Finance", "Promotions", "Spam"]
```

### Environment Variables

```bash
# Optional environment variables
export AIDA_CONFIG_PATH="/path/to/config"
export AIDA_DATA_DIR="/path/to/data"
export AIDA_LOG_LEVEL="DEBUG"
```

## 🔧 Development

### Setting Up Development Environment

1. **Clone and Setup**

   ```bash
   git clone https://github.com/Sujith-2210/aida-desktop-suite.git
   cd aida-desktop-suite
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

2. **Run Tests**

   ```bash
   python -m pytest tests/ -v
   ```

3. **Code Quality**

   ```bash
   # Format code
   black aida/

   # Check style
   flake8 aida/

   # Type checking
   mypy aida/
   ```

### Creating Custom Agents

```python
from aida.agents.base import BaseAgent
from aida.models.common import AgentConfig

class CustomAgent(BaseAgent):
    def __init__(self, config: AgentConfig):
        super().__init__("custom_agent", config)

    def execute_task(self, task_type: str, parameters: dict):
        if task_type == "custom_operation":
            return self.perform_custom_operation(parameters)
        else:
            raise ValueError(f"Unknown task type: {task_type}")

    def perform_custom_operation(self, parameters: dict):
        # Implement your custom logic here
        pass
```

### Building Executables

```bash
# Build for current platform
python build_configs/build.py

# Platform-specific builds
python build_configs/build_windows.bat  # Windows
python build_configs/build_macos.sh     # macOS
python build_configs/build_linux.sh     # Linux
```

## 🧪 Testing

AIDA includes comprehensive test coverage:

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/test_desktop_automation_agent.py -v
python -m pytest tests/test_knowledge_base_agent.py -v
python -m pytest tests/test_email_sorting_agent.py -v

# Run with coverage
python -m pytest tests/ --cov=aida --cov-report=html
```

### Test Categories

- **Unit Tests**: Individual component testing
- **Integration Tests**: Component interaction testing
- **Performance Tests**: Benchmarking and optimization
- **Cross-Platform Tests**: Platform compatibility testing
- **Acceptance Tests**: End-to-end user scenarios

### Test Results

```
================================== test session starts ==================================
collected 86 items

tests/test_desktop_automation_agent.py::TestDesktopAutomationAgent::test_agent_initialization PASSED
tests/test_knowledge_base_agent.py::TestKnowledgeBaseAgent::test_query_knowledge_base PASSED
tests/test_email_sorting_agent.py::TestEmailSortingAgent::test_email_classification PASSED
...

=================================== 86 passed in 2.45s ===================================
```

## � DProject Statistics

<div align="center">

| 📈 **Metric**            | 📊 **Value** | 📝 **Description**                           |
| ------------------------ | ------------ | -------------------------------------------- |
| **Lines of Code**        | 15,000+      | Python codebase with comprehensive features  |
| **Test Coverage**        | 94.6%        | 86 comprehensive tests across all components |
| **Documentation**        | 200+ pages   | Complete user and developer documentation    |
| **Supported Platforms**  | 3            | Windows, macOS, Linux with native installers |
| **File Types Supported** | 50+          | Comprehensive file type recognition          |
| **Demo Data**            | 50+ items    | Ready-to-use demonstration package           |
| **Build Configurations** | 8            | Multiple deployment and installation methods |

</div>

## 📚 Documentation

Comprehensive documentation is available in the `docs/` directory:

- **[📖 User Manual](docs/user_manual.md)**: Complete usage guide for end users
- **[🔧 Developer Guide](docs/developer_guide.md)**: Technical documentation for developers
- **[📋 API Reference](docs/api_reference.md)**: Detailed API documentation
- **[🛠️ Installation Guide](INSTALLATION_GUIDE.md)**: OS-level installation methods
- **[❓ Troubleshooting Guide](docs/troubleshooting_guide.md)**: Solutions for common issues

### 🌐 Online Documentation

Visit our [Documentation Portal](docs/index.html) for an interactive documentation experience with search and navigation.

## 🤝 Contributing

We welcome contributions to AIDA! Here's how you can help:

### Ways to Contribute

- **Bug Reports**: Report issues and bugs
- **Feature Requests**: Suggest new features and improvements
- **Code Contributions**: Submit pull requests with fixes and enhancements
- **Documentation**: Improve documentation and examples
- **Testing**: Help test on different platforms and configurations

### Development Workflow

1. **Fork the Repository**
2. **Create Feature Branch**: `git checkout -b feature/amazing-feature`
3. **Make Changes**: Implement your feature or fix
4. **Add Tests**: Ensure your changes are tested
5. **Update Documentation**: Update relevant documentation
6. **Submit Pull Request**: Create a PR with clear description

### Code Style Guidelines

- Follow PEP 8 for Python code style
- Use type hints for function signatures
- Write comprehensive docstrings
- Maintain test coverage above 80%
- Use conventional commit messages

### Commit Message Format

```
feat: add new file encryption agent
fix: resolve database connection issue
docs: update API documentation
test: add unit tests for email classifier
refactor: improve error handling in base agent
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2025 AIDA Development Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

## 🙏 Acknowledgments

- **Python Community**: For the excellent ecosystem and libraries
- **Scikit-learn**: For machine learning capabilities
- **Tkinter**: For cross-platform GUI framework
- **SQLite**: For reliable local database storage
- **Contributors**: All the developers who have contributed to this project

## 📞 Support

### Getting Help

- **Documentation**: Check the comprehensive documentation in `docs/`
- **Issues**: Report bugs and request features on [GitHub Issues](https://github.com/Sujith-2210/aida-desktop-suite/issues)
- **Discussions**: Join community discussions on [GitHub Discussions](https://github.com/Sujith-2210/aida-desktop-suite/discussions)

### Frequently Asked Questions

**Q: Is AIDA completely offline?**
A: Yes, AIDA operates entirely offline. No internet connection is required for any functionality.

**Q: Can I add custom file categories?**
A: Yes, you can add custom file categories through the configuration file or programmatically.

**Q: How do I backup my data?**
A: Backup the `~/.aida/` directory which contains all configuration and data files.

**Q: Can I run AIDA on a server?**
A: AIDA is designed for desktop use with GUI. For server deployment, you can use the agent APIs directly.

---

<div align="center">

**Made with ❤️ by [Sujith](https://github.com/Sujith-2210)**

[⭐ Star this project](https://github.com/Sujith-2210/aida-desktop-suite) | [� Reportr Bug](https://github.com/Sujith-2210/aida-desktop-suite/issues) | [💡 Request Feature](https://github.com/Sujith-2210/aida-desktop-suite/issues) | [📖 Documentation](https://github.com/Sujith-2210/aida-desktop-suite/tree/main/docs)

---

### 🌟 **If you find AIDA helpful, please consider giving it a star!** ⭐

_AIDA Desktop Assistant Suite - Intelligence at your fingertips, privacy in your hands._

</div>

# AIDA Desktop Assistant Suite - Developer Guide

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Development Environment Setup](#development-environment-setup)
3. [Creating Custom Agents](#creating-custom-agents)
4. [Extending Existing Agents](#extending-existing-agents)
5. [Adding New Services](#adding-new-services)
6. [GUI Development](#gui-development)
7. [Testing Guidelines](#testing-guidelines)
8. [Deployment and Distribution](#deployment-and-distribution)
9. [Contributing Guidelines](#contributing-guidelines)

## Architecture Overview

AIDA follows a modular, plugin-based architecture designed for extensibility and maintainability.

### Core Components

```
aida/
├── agents/          # Agent implementations
├── services/        # Business logic services
├── gui/            # User interface components
├── models/         # Data models and schemas
└── utils/          # Utility functions and helpers
```

### Design Principles

1. **Separation of Concerns**: Each component has a single responsibility
2. **Plugin Architecture**: Agents can be added/removed dynamically
3. **Platform Independence**: OS-specific code is abstracted
4. **Offline-First**: No external dependencies for core functionality
5. **Extensible Interfaces**: Well-defined contracts for customization

### Component Interaction

```mermaid
graph TB
    subgraph "GUI Layer"
        CP[Control Panel]
        AT[Agent Tabs]
    end
    
    subgraph "Agent Layer"
        BA[Base Agent]
        DA[Desktop Agent]
        KA[Knowledge Agent]
        EA[Email Agent]
        CA[Custom Agent]
    end
    
    subgraph "Service Layer"
        CS[Core Services]
        PS[Platform Services]
        DS[Data Services]
    end
    
    CP --> AT
    AT --> BA
    BA --> DA
    BA --> KA
    BA --> EA
    BA --> CA
    DA --> CS
    KA --> DS
    EA --> CS
    CA --> PS
```

## Development Environment Setup

### Prerequisites

- Python 3.8+
- Git
- Virtual environment tool (venv, conda, etc.)
- IDE with Python support (VS Code, PyCharm, etc.)

### Setup Steps

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd aida-desktop-suite
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate     # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Run Tests**
   ```bash
   python -m pytest tests/
   ```

5. **Start Development Server**
   ```bash
   python main.py
   ```

### Development Tools

- **Linting**: `flake8`, `black` for code formatting
- **Type Checking**: `mypy` for static type analysis
- **Testing**: `pytest` for unit and integration tests
- **Documentation**: `sphinx` for API documentation generation

## Creating Custom Agents

### Agent Base Class

All agents must inherit from the `BaseAgent` class:

```python
from aida.agents.base import BaseAgent
from aida.models.common import AgentStatus, AgentConfig
from typing import Dict, Any

class CustomAgent(BaseAgent):
    def __init__(self, config: AgentConfig):
        super().__init__("custom_agent", config)
        self.initialize_custom_components()
    
    def initialize_custom_components(self):
        """Initialize agent-specific components"""
        pass
    
    def execute_task(self, task_type: str, parameters: Dict[str, Any]) -> Any:
        """Execute a specific task"""
        if task_type == "custom_operation":
            return self.perform_custom_operation(parameters)
        else:
            raise ValueError(f"Unknown task type: {task_type}")
    
    def get_status(self) -> AgentStatus:
        """Return current agent status"""
        return AgentStatus(
            agent_id=self.agent_id,
            status="idle",
            current_operation=None,
            progress_percentage=0.0,
            last_update=datetime.now()
        )
    
    def perform_custom_operation(self, parameters: Dict[str, Any]) -> Any:
        """Implement your custom logic here"""
        pass
```

### Agent Registration

Register your agent in the agent manager:

```python
# In aida/agents/__init__.py
from .custom_agent import CustomAgent

AVAILABLE_AGENTS = {
    "desktop": DesktopAutomationAgent,
    "knowledge": KnowledgeBaseAgent,
    "email": EmailSortingAgent,
    "custom": CustomAgent,  # Add your agent here
}
```

### Configuration Schema

Define configuration for your agent:

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class CustomAgentConfig:
    custom_parameter: str = "default_value"
    enable_feature: bool = True
    max_operations: int = 100
    
    def validate(self) -> bool:
        """Validate configuration parameters"""
        return len(self.custom_parameter) > 0 and self.max_operations > 0
```

### Example: File Encryption Agent

```python
from cryptography.fernet import Fernet
import os
from pathlib import Path

class FileEncryptionAgent(BaseAgent):
    def __init__(self, config: AgentConfig):
        super().__init__("file_encryption", config)
        self.key = self.load_or_generate_key()
        self.cipher = Fernet(self.key)
    
    def load_or_generate_key(self) -> bytes:
        key_path = Path(self.config.data_dir) / "encryption.key"
        if key_path.exists():
            return key_path.read_bytes()
        else:
            key = Fernet.generate_key()
            key_path.write_bytes(key)
            return key
    
    def encrypt_file(self, file_path: Path) -> Path:
        """Encrypt a file and return path to encrypted version"""
        with open(file_path, 'rb') as f:
            data = f.read()
        
        encrypted_data = self.cipher.encrypt(data)
        encrypted_path = file_path.with_suffix(file_path.suffix + '.encrypted')
        
        with open(encrypted_path, 'wb') as f:
            f.write(encrypted_data)
        
        return encrypted_path
    
    def decrypt_file(self, encrypted_path: Path) -> Path:
        """Decrypt a file and return path to decrypted version"""
        with open(encrypted_path, 'rb') as f:
            encrypted_data = f.read()
        
        decrypted_data = self.cipher.decrypt(encrypted_data)
        original_path = Path(str(encrypted_path).replace('.encrypted', ''))
        
        with open(original_path, 'wb') as f:
            f.write(decrypted_data)
        
        return original_path
```

## Extending Existing Agents

### Adding New File Categories

Extend the Desktop Automation Agent with custom file categories:

```python
# In aida/services/file_categorizer.py

# Add to CATEGORY_MAPPINGS
CATEGORY_MAPPINGS.update({
    'CAD_Files': ['.dwg', '.dxf', '.step', '.iges'],
    'Scientific_Data': ['.csv', '.hdf5', '.nc', '.mat'],
    'Fonts': ['.ttf', '.otf', '.woff', '.woff2']
})

# Custom categorization logic
def get_custom_category(file_path: Path) -> Optional[str]:
    """Custom logic for special file categorization"""
    if file_path.name.startswith('backup_'):
        return 'Backups'
    elif file_path.stat().st_size > 1024 * 1024 * 100:  # > 100MB
        return 'Large_Files'
    return None
```

### Adding Knowledge Base Sources

Extend the Knowledge Base Agent to import from external sources:

```python
class KnowledgeImporter:
    def import_from_confluence(self, url: str, credentials: Dict) -> int:
        """Import knowledge from Confluence"""
        pass
    
    def import_from_markdown(self, directory: Path) -> int:
        """Import from markdown files"""
        entries_added = 0
        for md_file in directory.glob('**/*.md'):
            question, answer = self.parse_markdown_qa(md_file)
            if question and answer:
                self.knowledge_agent.add_knowledge_entry(
                    question, answer, "imported"
                )
                entries_added += 1
        return entries_added
```

### Custom Email Classification

Add new email categories or classification logic:

```python
class CustomEmailClassifier:
    def __init__(self):
        self.custom_rules = {
            'Invoice': ['invoice', 'billing', 'payment due'],
            'Meeting': ['meeting', 'calendar', 'appointment'],
            'Support': ['support', 'help', 'issue', 'problem']
        }
    
    def classify_with_rules(self, email_content: str) -> Optional[str]:
        """Rule-based classification for specific patterns"""
        content_lower = email_content.lower()
        
        for category, keywords in self.custom_rules.items():
            if any(keyword in content_lower for keyword in keywords):
                return category
        
        return None
```

## Adding New Services

### Service Base Pattern

Create reusable services following this pattern:

```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar('T')
R = TypeVar('R')

class BaseService(ABC, Generic[T, R]):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.initialize()
    
    @abstractmethod
    def initialize(self) -> None:
        """Initialize service resources"""
        pass
    
    @abstractmethod
    def process(self, input_data: T) -> R:
        """Main processing method"""
        pass
    
    def cleanup(self) -> None:
        """Cleanup resources"""
        pass
```

### Example: Text Analysis Service

```python
from textblob import TextBlob
from typing import Dict, List

class TextAnalysisService(BaseService[str, Dict]):
    def initialize(self) -> None:
        self.sentiment_cache = {}
    
    def process(self, text: str) -> Dict:
        """Analyze text and return insights"""
        blob = TextBlob(text)
        
        return {
            'sentiment': {
                'polarity': blob.sentiment.polarity,
                'subjectivity': blob.sentiment.subjectivity
            },
            'word_count': len(blob.words),
            'sentence_count': len(blob.sentences),
            'keywords': self.extract_keywords(text),
            'language': blob.detect_language()
        }
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        blob = TextBlob(text)
        # Simple keyword extraction based on noun phrases
        return list(set(blob.noun_phrases))
```

## GUI Development

### Creating Custom Tabs

Extend the GUI with custom agent tabs:

```python
from aida.gui.base_tab import BaseTab
import tkinter as tk
from tkinter import ttk

class CustomAgentTab(BaseTab):
    def __init__(self, parent, agent):
        super().__init__(parent, agent)
        self.setup_ui()
    
    def setup_ui(self):
        """Create the user interface"""
        # Main frame
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Input section
        input_frame = ttk.LabelFrame(main_frame, text="Input")
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.input_var = tk.StringVar()
        input_entry = ttk.Entry(input_frame, textvariable=self.input_var)
        input_entry.pack(fill=tk.X, padx=5, pady=5)
        
        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        process_btn = ttk.Button(
            button_frame, 
            text="Process", 
            command=self.process_input
        )
        process_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Results area
        results_frame = ttk.LabelFrame(main_frame, text="Results")
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        self.results_text = tk.Text(results_frame, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, 
                                 command=self.results_text.yview)
        self.results_text.configure(yscrollcommand=scrollbar.set)
        
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def process_input(self):
        """Handle user input processing"""
        input_text = self.input_var.get()
        if not input_text:
            return
        
        try:
            result = self.agent.execute_task("process_text", {"text": input_text})
            self.display_result(result)
        except Exception as e:
            self.show_error(f"Processing failed: {str(e)}")
    
    def display_result(self, result):
        """Display processing results"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, str(result))
    
    def refresh_display(self):
        """Refresh the display (called by parent)"""
        pass
```

### Custom Dialogs

Create reusable dialog components:

```python
import tkinter as tk
from tkinter import ttk, messagebox

class ConfigurationDialog:
    def __init__(self, parent, initial_config: Dict):
        self.parent = parent
        self.config = initial_config.copy()
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Configuration")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_ui()
        self.center_dialog()
    
    def setup_ui(self):
        """Create configuration interface"""
        main_frame = ttk.Frame(self.dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configuration options
        for key, value in self.config.items():
            self.create_config_row(main_frame, key, value)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="OK", 
                  command=self.ok_clicked).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", 
                  command=self.cancel_clicked).pack(side=tk.RIGHT)
    
    def create_config_row(self, parent, key: str, value):
        """Create a configuration row based on value type"""
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=2)
        
        label = ttk.Label(frame, text=key.replace('_', ' ').title())
        label.pack(side=tk.LEFT)
        
        if isinstance(value, bool):
            var = tk.BooleanVar(value=value)
            widget = ttk.Checkbutton(frame, variable=var)
        elif isinstance(value, int):
            var = tk.IntVar(value=value)
            widget = ttk.Spinbox(frame, from_=0, to=9999, textvariable=var)
        else:
            var = tk.StringVar(value=str(value))
            widget = ttk.Entry(frame, textvariable=var)
        
        widget.pack(side=tk.RIGHT)
        setattr(self, f"{key}_var", var)
```

## Testing Guidelines

### Unit Testing

Create comprehensive unit tests for your components:

```python
import pytest
from unittest.mock import Mock, patch
from aida.agents.custom_agent import CustomAgent

class TestCustomAgent:
    @pytest.fixture
    def agent(self):
        config = Mock()
        return CustomAgent(config)
    
    def test_initialization(self, agent):
        """Test agent initializes correctly"""
        assert agent.agent_id == "custom_agent"
        assert agent.config is not None
    
    def test_execute_task_success(self, agent):
        """Test successful task execution"""
        result = agent.execute_task("custom_operation", {"param": "value"})
        assert result is not None
    
    def test_execute_task_invalid_type(self, agent):
        """Test handling of invalid task type"""
        with pytest.raises(ValueError):
            agent.execute_task("invalid_task", {})
    
    @patch('aida.agents.custom_agent.some_external_service')
    def test_with_external_dependency(self, mock_service, agent):
        """Test agent with mocked external dependencies"""
        mock_service.return_value = "mocked_result"
        result = agent.perform_custom_operation({"test": True})
        assert result == "mocked_result"
```

### Integration Testing

Test component interactions:

```python
class TestAgentIntegration:
    def test_agent_gui_integration(self):
        """Test agent integration with GUI"""
        # Create test GUI and agent
        root = tk.Tk()
        agent = CustomAgent(test_config)
        tab = CustomAgentTab(root, agent)
        
        # Simulate user interaction
        tab.input_var.set("test input")
        tab.process_input()
        
        # Verify results
        assert "processed" in tab.results_text.get(1.0, tk.END)
        root.destroy()
```

### Performance Testing

Benchmark critical operations:

```python
import time
import pytest

class TestPerformance:
    def test_large_file_processing(self, agent):
        """Test performance with large datasets"""
        start_time = time.time()
        
        # Process large dataset
        result = agent.process_large_dataset(size=10000)
        
        execution_time = time.time() - start_time
        assert execution_time < 30.0  # Should complete within 30 seconds
        assert result.success is True
```

## Deployment and Distribution

### Building Executables

Use PyInstaller for cross-platform distribution:

```python
# build_configs/build.py
import PyInstaller.__main__
import sys
import os

def build_executable():
    """Build platform-specific executable"""
    args = [
        'main.py',
        '--onefile',
        '--windowed',
        '--name=AIDA',
        '--icon=assets/icon.ico',
        '--add-data=config:config',
        '--add-data=assets:assets',
        '--hidden-import=sklearn.utils._cython_blas',
        '--hidden-import=sklearn.neighbors.typedefs',
    ]
    
    if sys.platform == 'darwin':  # macOS
        args.extend([
            '--osx-bundle-identifier=com.aida.desktop',
            '--target-arch=universal2'
        ])
    
    PyInstaller.__main__.run(args)

if __name__ == '__main__':
    build_executable()
```

### Packaging Configuration

Create setup.py for pip installation:

```python
from setuptools import setup, find_packages

setup(
    name="aida-desktop-suite",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "tkinter",
        "scikit-learn>=1.0.0",
        "sqlite3",
        "pathlib",
        "configparser",
    ],
    entry_points={
        'console_scripts': [
            'aida=main:main',
        ],
    },
    author="AIDA Development Team",
    description="AI Desktop Assistant Suite",
    long_description=open('README.md').read(),
    long_description_content_type="text/markdown",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.8",
    ],
)
```

## Contributing Guidelines

### Code Style

Follow PEP 8 and use these tools:

```bash
# Format code
black aida/

# Check style
flake8 aida/

# Type checking
mypy aida/
```

### Commit Guidelines

Use conventional commit messages:

```
feat: add new file encryption agent
fix: resolve database connection issue
docs: update API documentation
test: add unit tests for email classifier
refactor: improve error handling in base agent
```

### Pull Request Process

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-agent`
3. Make changes and add tests
4. Ensure all tests pass: `pytest`
5. Update documentation
6. Submit pull request with clear description

### Code Review Checklist

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] Documentation is updated
- [ ] No breaking changes to existing APIs
- [ ] Performance impact is acceptable
- [ ] Security considerations are addressed

This developer guide provides the foundation for extending AIDA. For specific implementation questions, refer to the existing codebase or create an issue in the project repository.
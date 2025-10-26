# 🤝 Contributing to AIDA Desktop Assistant Suite

Thank you for your interest in contributing to AIDA! We welcome contributions from developers of all skill levels.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)
- [Development Workflow](#development-workflow)
- [Code Style Guidelines](#code-style-guidelines)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Guidelines](#documentation-guidelines)

## 📜 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code.

### Our Standards

- **Be respectful**: Treat everyone with respect and kindness
- **Be inclusive**: Welcome newcomers and help them get started
- **Be collaborative**: Work together to improve the project
- **Be constructive**: Provide helpful feedback and suggestions

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- Basic understanding of Python and GUI development
- Familiarity with machine learning concepts (for ML-related contributions)

### First Contribution

Looking for a good first issue? Check out issues labeled with:
- `good first issue` - Perfect for newcomers
- `help wanted` - We need community help
- `documentation` - Improve our docs
- `bug` - Fix existing issues

## 🔧 Development Setup

1. **Fork the Repository**
   ```bash
   # Fork on GitHub, then clone your fork
   git clone https://github.com/YOUR_USERNAME/aida-desktop-suite.git
   cd aida-desktop-suite
   ```

2. **Set Up Development Environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows
   
   # Install dependencies
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Set Up Pre-commit Hooks** (Optional but recommended)
   ```bash
   pip install pre-commit
   pre-commit install
   ```

4. **Verify Setup**
   ```bash
   # Run tests
   python -m pytest tests/ -v
   
   # Run the application
   python main.py
   ```

## 📝 Contributing Guidelines

### Types of Contributions

We welcome several types of contributions:

#### 🐛 Bug Fixes
- Fix existing bugs and issues
- Improve error handling
- Enhance stability and reliability

#### ✨ New Features
- Add new agents or functionality
- Improve existing features
- Add platform-specific enhancements

#### 📚 Documentation
- Improve README and documentation
- Add code comments and docstrings
- Create tutorials and examples

#### 🧪 Testing
- Add unit tests and integration tests
- Improve test coverage
- Add performance benchmarks

#### 🎨 UI/UX Improvements
- Enhance the GUI interface
- Improve user experience
- Add accessibility features

#### ⚡ Performance Optimizations
- Optimize algorithms and data structures
- Reduce memory usage
- Improve startup time

## 🔄 Pull Request Process

### Before Submitting

1. **Check existing issues and PRs** to avoid duplicates
2. **Create an issue** for major changes to discuss the approach
3. **Fork the repository** and create a feature branch
4. **Write tests** for your changes
5. **Update documentation** as needed

### Submitting Your PR

1. **Create a Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

2. **Make Your Changes**
   - Write clean, readable code
   - Follow our coding standards
   - Add appropriate tests
   - Update documentation

3. **Test Your Changes**
   ```bash
   # Run all tests
   python -m pytest tests/ -v
   
   # Run specific tests
   python -m pytest tests/test_your_feature.py -v
   
   # Check code style
   black aida/
   flake8 aida/
   mypy aida/
   ```

4. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "feat: add new file encryption agent"
   ```

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```
   Then create a Pull Request on GitHub.

### PR Requirements

- [ ] **Clear description** of changes and motivation
- [ ] **Tests pass** locally and in CI
- [ ] **Code follows** style guidelines
- [ ] **Documentation updated** if needed
- [ ] **No breaking changes** (or clearly documented)
- [ ] **Linked to relevant issue** (if applicable)

## 🐛 Issue Reporting

### Bug Reports

When reporting bugs, please include:

- **Clear title** and description
- **Steps to reproduce** the issue
- **Expected vs actual behavior**
- **Environment information** (OS, Python version, etc.)
- **Screenshots or logs** if applicable

### Feature Requests

When requesting features, please include:

- **Clear description** of the feature
- **Use case** and motivation
- **Proposed implementation** (if you have ideas)
- **Alternative solutions** considered

## 🔄 Development Workflow

### Branch Naming Convention

- `feature/feature-name` - New features
- `fix/bug-description` - Bug fixes
- `docs/documentation-update` - Documentation changes
- `test/test-improvements` - Testing improvements
- `refactor/code-cleanup` - Code refactoring

### Commit Message Convention

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(desktop): add file encryption support
fix(email): resolve classification accuracy issue
docs(readme): update installation instructions
test(knowledge): add fuzzy search unit tests
```

## 🎨 Code Style Guidelines

### Python Code Style

We follow PEP 8 with some modifications:

- **Line length**: 88 characters (Black default)
- **Indentation**: 4 spaces
- **Quotes**: Double quotes for strings
- **Imports**: Organized with isort

### Code Formatting

We use automated tools for consistent formatting:

```bash
# Format code
black aida/

# Sort imports
isort aida/

# Check style
flake8 aida/

# Type checking
mypy aida/
```

### Code Quality Standards

- **Type hints**: Use type hints for function signatures
- **Docstrings**: Write comprehensive docstrings for classes and functions
- **Error handling**: Implement proper exception handling
- **Logging**: Use appropriate logging levels
- **Comments**: Add comments for complex logic

### Example Code Structure

```python
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class ExampleAgent:
    """
    Example agent demonstrating code style standards.
    
    This agent provides example functionality for demonstration
    purposes and follows AIDA coding conventions.
    
    Attributes:
        config: Agent configuration object
        name: Human-readable agent name
    """
    
    def __init__(self, config: AgentConfig) -> None:
        """
        Initialize the example agent.
        
        Args:
            config: Configuration object containing agent settings
            
        Raises:
            ValueError: If configuration is invalid
        """
        self.config = config
        self.name = "Example Agent"
        logger.info(f"Initialized {self.name}")
    
    def process_data(self, data: List[Dict[str, str]]) -> Optional[Dict[str, int]]:
        """
        Process input data and return results.
        
        Args:
            data: List of data dictionaries to process
            
        Returns:
            Dictionary containing processing results, or None if no data
            
        Raises:
            ProcessingError: If data processing fails
        """
        if not data:
            logger.warning("No data provided for processing")
            return None
            
        try:
            # Process data here
            results = {"processed": len(data)}
            logger.info(f"Processed {len(data)} items successfully")
            return results
            
        except Exception as e:
            logger.error(f"Data processing failed: {e}")
            raise ProcessingError(f"Failed to process data: {e}") from e
```

## 🧪 Testing Guidelines

### Test Structure

- **Unit tests**: Test individual functions and classes
- **Integration tests**: Test component interactions
- **End-to-end tests**: Test complete workflows
- **Performance tests**: Benchmark critical operations

### Writing Tests

```python
import pytest
from unittest.mock import Mock, patch
from aida.agents.example import ExampleAgent

class TestExampleAgent:
    """Test suite for ExampleAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create test agent instance."""
        config = Mock()
        return ExampleAgent(config)
    
    def test_initialization(self, agent):
        """Test agent initialization."""
        assert agent.name == "Example Agent"
        assert agent.config is not None
    
    def test_process_data_success(self, agent):
        """Test successful data processing."""
        test_data = [{"key": "value1"}, {"key": "value2"}]
        result = agent.process_data(test_data)
        
        assert result is not None
        assert result["processed"] == 2
    
    def test_process_data_empty(self, agent):
        """Test processing with empty data."""
        result = agent.process_data([])
        assert result is None
    
    @patch('aida.agents.example.logger')
    def test_process_data_logging(self, mock_logger, agent):
        """Test that processing logs appropriately."""
        test_data = [{"key": "value"}]
        agent.process_data(test_data)
        
        mock_logger.info.assert_called_with("Processed 1 items successfully")
```

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_example_agent.py -v

# Run with coverage
python -m pytest tests/ --cov=aida --cov-report=html

# Run performance tests
python -m pytest tests/performance/ -v
```

## 📚 Documentation Guidelines

### Documentation Types

- **Code documentation**: Docstrings and comments
- **User documentation**: User manual and guides
- **Developer documentation**: API reference and architecture
- **README updates**: Installation and usage instructions

### Writing Documentation

- **Clear and concise**: Use simple, direct language
- **Examples included**: Provide code examples and use cases
- **Up-to-date**: Keep documentation synchronized with code
- **Accessible**: Consider different skill levels

### Documentation Format

We use Markdown for documentation with the following structure:

```markdown
# Title

Brief description of the topic.

## Overview

Detailed explanation of the concept or feature.

## Usage

### Basic Usage

```python
# Code example
example_code()
```

### Advanced Usage

More complex examples and use cases.

## Parameters

- `param1` (str): Description of parameter
- `param2` (int, optional): Optional parameter description

## Returns

Description of return values.

## Examples

Real-world usage examples.

## See Also

Links to related documentation.
```

## 🏷️ Release Process

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version number bumped
- [ ] Changelog updated
- [ ] Release notes prepared
- [ ] Executables built and tested

## 🆘 Getting Help

### Community Support

- **GitHub Issues**: Report bugs and request features
- **GitHub Discussions**: Ask questions and share ideas
- **Documentation**: Check our comprehensive docs

### Development Questions

If you have questions about:
- **Architecture**: Check the developer guide
- **APIs**: See the API reference
- **Testing**: Look at existing test examples
- **Deployment**: Review build configurations

## 🙏 Recognition

Contributors are recognized in several ways:

- **Contributors list**: Added to README and documentation
- **Release notes**: Mentioned in release announcements
- **GitHub insights**: Contributions tracked automatically

## 📞 Contact

- **Project Maintainer**: [Sujith](https://github.com/Sujith-2210)
- **Repository**: [AIDA Desktop Suite](https://github.com/Sujith-2210/aida-desktop-suite)
- **Issues**: [GitHub Issues](https://github.com/Sujith-2210/aida-desktop-suite/issues)

---

Thank you for contributing to AIDA Desktop Assistant Suite! Your contributions help make this project better for everyone. 🚀
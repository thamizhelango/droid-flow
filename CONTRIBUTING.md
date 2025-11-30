# Contributing to DroidFlow AI

Thank you for your interest in contributing to DroidFlow AI! This document provides guidelines and instructions for contributing to this agentic AI platform for Android automation.

## Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct. Please be respectful and constructive in all interactions.

## How to Contribute

### Reporting Bugs

1. **Check existing issues** - Search to see if the bug has already been reported
2. **Create a detailed report** including:
   - Clear description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version, etc.)
   - Relevant logs or error messages

### Suggesting Features

1. **Check existing issues** for similar suggestions
2. **Create a feature request** with:
   - Clear description of the feature
   - Use case / motivation
   - Proposed implementation (if any)

### Submitting Code

1. **Fork the repository**
2. **Create a feature branch** from `main`
3. **Make your changes**
4. **Write/update tests**
5. **Run the test suite**
6. **Submit a pull request**

## Development Setup

### Prerequisites

- Python 3.10+
- ADB (Android Debug Bridge)
- Git

### Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/droidflow-ai.git
cd droidflow-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src --cov-report=html

# Run specific tests
pytest tests/test_client.py -v
```

### Code Style

We use the following tools to maintain code quality:

- **ruff** - Linting and formatting
- **mypy** - Type checking
- **black** - Code formatting
- **isort** - Import sorting

```bash
# Run linting
ruff check src/

# Run type checking
mypy src/

# Format code
black src/
isort src/
```

### Pre-commit Hooks

Pre-commit hooks run automatically on `git commit`:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.6.0
    hooks:
      - id: mypy
        additional_dependencies: [pydantic, fastapi]
```

## Pull Request Guidelines

### Before Submitting

- [ ] Code follows the project style guide
- [ ] All tests pass
- [ ] New code is covered by tests
- [ ] Documentation is updated if needed
- [ ] Commit messages are clear and descriptive

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Refactoring
- [ ] Other (please describe)

## Testing
How was this tested?

## Checklist
- [ ] Tests pass
- [ ] Code is formatted
- [ ] Documentation updated
```

### Commit Messages

Use clear, descriptive commit messages:

```
feat: add webhook callback support for tasks
fix: resolve screenshot capture on Android 13+
docs: update n8n integration guide
refactor: simplify device connection logic
test: add tests for multi-device scenarios
```

## Project Structure

```
gelab-zero/
├── src/
│   ├── gelab_client/     # Client library
│   │   ├── client.py     # Main client class
│   │   ├── device.py     # Device management
│   │   ├── tasks.py      # Task definitions
│   │   └── langchain.py  # LangChain integration
│   ├── api/              # REST API
│   │   ├── server.py     # FastAPI app
│   │   └── routes.py     # API endpoints
│   └── examples/         # Example scripts
├── tests/                # Test suite
├── docs/                 # Documentation
├── n8n-workflows/        # n8n workflow templates
└── docker/               # Docker configuration
```

## Testing Guidelines

### Writing Tests

```python
# tests/test_device.py
import pytest
from src.gelab_client.device import Device, DeviceStatus

@pytest.fixture
def mock_device():
    return Device(id="test-device-001")

def test_device_creation(mock_device):
    assert mock_device.id == "test-device-001"
    assert mock_device.status == DeviceStatus.DISCONNECTED

@pytest.mark.asyncio
async def test_device_connect(mock_device, mocker):
    # Mock ADB command
    mocker.patch.object(mock_device, '_run_adb_command', return_value="test-device-001\tdevice")
    
    result = await mock_device.connect()
    assert result is True
    assert mock_device.status == DeviceStatus.CONNECTED
```

### Test Categories

- **Unit tests** - Test individual functions/classes
- **Integration tests** - Test component interactions
- **E2E tests** - Test full workflows (requires device)

## Documentation Guidelines

### Code Documentation

Use docstrings for all public APIs:

```python
async def execute(self, task: Task) -> TaskResult:
    """
    Execute an automation task on an Android device.
    
    Args:
        task: Task object containing automation instructions.
        
    Returns:
        TaskResult with execution details and any extracted data.
        
    Raises:
        ConnectionError: If device is not connected.
        TimeoutError: If task exceeds timeout limit.
        
    Example:
        >>> result = await client.execute(Task(description="Open Settings"))
        >>> print(result.success)
        True
    """
```

### User Documentation

- Keep documentation up-to-date with code changes
- Include practical examples
- Document both happy path and error cases

## Release Process

1. Update version in `src/gelab_client/__init__.py`
2. Update CHANGELOG.md
3. Create release PR
4. After merge, tag release: `git tag v1.0.0`
5. Push tag: `git push origin v1.0.0`
6. GitHub Actions will build and publish

## Getting Help

- **Questions** - Open a Discussion
- **Bugs** - Open an Issue
- **Features** - Open an Issue with "enhancement" label
- **Security** - Email security@example.com

## Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes
- GitHub contributors page

Thank you for contributing to DroidFlow AI! 🚀


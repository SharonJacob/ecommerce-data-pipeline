# Development Guide

Development tools, code quality, linting, and contribution guidelines.

## 🛠️ Development Tools

This project uses professional development tools equivalent to Node.js ESLint/Prettier for Python.

### Quick Setup

```bash
# Install development dependencies
pip install -e ".[dev]"

# Set up git hooks (recommended)
make pre-commit
```

## 📋 Available Commands

### Code Quality Commands

```bash
# Auto-format code (like Prettier)
make format

# Check code quality (like ESLint)
make lint

# Auto-fix ALL issues (imports, format, style)
make cleanup
# or: python scripts/cleanup_code.py

# Remove unused imports only
make fix-imports
```

### Individual Tools

```bash
# Format code with Black (Python's Prettier)
black src/ tests/ scripts/ --line-length 88

# Organize imports with isort
isort src/ tests/ scripts/

# Remove unused imports and variables
autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/

# Check for unused code (dead code detection)
vulture src/ --min-confidence 80

# Lint with Flake8 (Python's ESLint)
flake8 src/ --max-line-length=88 --extend-ignore=E203,W503

# Type checking with MyPy
mypy src/

# Security linting with Bandit
bandit -r src/
```

## 🔧 Tool Configuration

### Tools Used

| Tool | Purpose | Config File |
|------|---------|------------|
| **Black** | Code formatting (like Prettier) | `pyproject.toml` |
| **isort** | Import sorting | `pyproject.toml` |
| **Flake8** | Linting (like ESLint) | `pyproject.toml` |
| **MyPy** | Type checking | `pyproject.toml` |
| **Bandit** | Security linting | `pyproject.toml` |
| **autoflake** | Remove unused imports | `pyproject.toml` |
| **vulture** | Dead code detection | `pyproject.toml` |

### Configuration in `pyproject.toml`

```toml
[tool.black]
line-length = 88
target-version = ['py39']

[tool.isort]
profile = "black"
multi_line_output = 3

[tool.flake8]
max-line-length = 88
extend-ignore = ["E203", "W503"]

[tool.autoflake]
remove-all-unused-imports = true
remove-unused-variables = true
```

## 🪝 Pre-commit Hooks

### Installation

```bash
# Install hooks
pre-commit install

# Run on all files
pre-commit run --all-files
```

### What Happens on Each Commit

1. Auto-format code with Black
2. Organize imports with isort
3. Remove unused imports with autoflake
4. Lint with Flake8
5. Security scan with Bandit
6. Check for large files and conflicts

## 🔄 Development Workflow

### Typical Development Cycle

```bash
# 1. Make code changes

# 2. Auto-fix all issues
make cleanup

# 3. Check remaining issues
make lint

# 4. Run tests
make test

# 5. Commit (pre-commit hooks run automatically)
git add .
git commit -m "Your changes"
```

### Before Committing Large Changes

```bash
# Full quality check
make check  # Runs format + lint + test

# Or step by step
make format    # Format code
make lint      # Check quality
make test      # Run tests
```

## 🎯 Code Standards

### Python Style Guide

- **Line length**: 88 characters (Black default)
- **Import organization**: stdlib, third-party, local (isort)
- **Type hints**: Required for public functions
- **Docstrings**: Google style for classes and functions

### Example Code Style

```python
"""Module docstring describing purpose."""

from typing import Dict, List, Optional

import polars as pl
import pandas as pd

from src.utils.config import config


class DataProcessor:
    """Process e-commerce data with type safety."""

    def __init__(self, chunk_size: int = 100000) -> None:
        """Initialize processor with chunk size."""
        self.chunk_size = chunk_size

    def process_data(
        self,
        data: pl.DataFrame,
        columns: Optional[List[str]] = None
    ) -> Dict[str, pl.DataFrame]:
        """Process data and return results.

        Args:
            data: Input dataframe to process
            columns: Optional list of columns to process

        Returns:
            Dictionary of processed dataframes
        """
        # Implementation here
        pass
```

## 🧹 Automated Code Cleanup

The `cleanup_code.py` script automatically:
- ✅ Removes unused imports and variables
- ✅ Organizes imports (stdlib, third-party, local)
- ✅ Formats code with Black (consistent style)
- ✅ Checks for remaining lint issues
- ✅ Detects dead/unused code

```bash
python scripts/cleanup_code.py
```

## 🔍 IDE Integration

### VS Code Setup

Add to `.vscode/settings.json`:
```json
{
  "python.defaultInterpreterPath": ".venv/bin/python",
  "python.formatting.provider": "black",
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  }
}
```

### PyCharm Setup

1. Install plugins: Black, isort
2. Configure external tools for linting
3. Set up file watchers for auto-formatting

## 📊 Code Quality Metrics

### Pre-commit Success Criteria

- ✅ All code formatted with Black
- ✅ Imports organized with isort
- ✅ No unused imports or variables
- ✅ No Flake8 violations
- ✅ No security issues (Bandit)
- ✅ Type checking passes (MyPy)

### Continuous Integration

```yaml
# .github/workflows/quality.yml
name: Code Quality
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: make lint
      - run: make test
```

## 🚫 Common Issues

### Import Organization

**Problem**: Imports not properly organized
```python
# Bad
import pandas as pd
from src.utils import config
import polars as pl
import os
```

**Solution**: Use isort
```python
# Good
import os

import pandas as pd
import polars as pl

from src.utils import config
```

### Unused Code

**Problem**: Unused imports and variables
```python
# Bad
import pandas as pd  # Never used
import polars as pl

def process_data():
    unused_var = "test"  # Never used
    return pl.DataFrame()
```

**Solution**: Use autoflake
```python
# Good
import polars as pl

def process_data():
    return pl.DataFrame()
```

## 📚 Contributing Guidelines

1. **Fork the repository**
2. **Create feature branch**: `git checkout -b feature/your-feature`
3. **Follow code standards**: Run `make cleanup`
4. **Add tests**: Ensure test coverage
5. **Run quality checks**: `make check`
6. **Commit changes**: Follow conventional commits
7. **Submit pull request**: Include description and tests

### Commit Message Format

```
type(scope): description

Examples:
feat(ui): add analytics dashboard
fix(cleaning): handle null values properly
docs(readme): update setup instructions
```

## 🎛️ Make Commands Reference

### Setup
```bash
make install      # Install production deps
make dev-install  # Install dev deps + tools
make pre-commit   # Setup git hooks
```

### Code Quality
```bash
make format       # Format with Black + isort
make lint         # Run all linters
make lint-fix     # Auto-fix issues
make type-check   # Run MyPy type checking
make check-unused # Find dead code
```

### Development
```bash
make test         # Run tests with coverage
make test-fast    # Parallel testing
make clean        # Clean cache files
make docs         # Generate documentation
make check        # Full quality check
make dev          # Quick dev cycle (format + test)
```

This provides the same professional development experience as Node.js projects with automatic code formatting, linting, import management, and quality enforcement!

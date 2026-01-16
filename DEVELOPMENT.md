# 🔧 Development Guide - Code Quality & Cleanup Tools

## Quick Reference for Python Development Tools

This guide provides quick commands for maintaining code quality using Python's equivalent of ESLint, Prettier, and other Node.js development tools.

## 🚀 Quick Commands

### Essential Commands
```bash
# Auto-fix everything (recommended)
dev cleanup                    # Windows
make lint-fix                 # Linux/macOS

# Format code only  
dev format                    # Windows
make format                   # Linux/macOS

# Check code quality
dev lint                      # Windows  
make lint                     # Linux/macOS
```

## 🛠️ Individual Tools

### Code Formatting (Python's Prettier)
```bash
# Format with Black
black src/ tests/ scripts/ --line-length 88

# Check formatting without changing
black src/ --check --diff

# Format specific file
black src/main_pipeline.py
```

### Import Management
```bash
# Remove unused imports and variables
autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/

# Organize imports  
isort src/ tests/ scripts/

# Check import organization
isort src/ --check-only --diff
```

### Code Linting (Python's ESLint)
```bash
# Check code style
flake8 src/ --max-line-length=88 --extend-ignore=E203,W503

# Type checking
mypy src/

# Security linting
bandit -r src/
```

### Dead Code Detection
```bash
# Find unused code
vulture src/ --min-confidence 80

# Find unused imports only
unimport --check src/
```

## 🔄 Automated Workflows

### Pre-commit Hooks (Automatic on Git Commit)
```bash
# Install hooks (run once)
pre-commit install

# Run manually on all files
pre-commit run --all-files

# Update hook versions
pre-commit autoupdate
```

### Comprehensive Cleanup Script
```bash
# Run full cleanup (recommended before commits)
python scripts/cleanup_code.py

# What it does:
# 1. Removes unused imports and variables
# 2. Organizes imports properly  
# 3. Formats code with Black
# 4. Reports remaining issues
# 5. Shows files processed
```

## 📋 Error Codes Reference

### Common Flake8 Errors
| Code | Description | Fix |
|------|-------------|-----|
| F401 | Unused import | Remove with autoflake |
| F841 | Unused variable | Remove with autoflake |
| E501 | Line too long | Auto-fix with Black |
| E722 | Bare except | Add specific exception |
| W291 | Trailing whitespace | Auto-fix with Black |
| E203 | Whitespace before ':' | Ignored (Black conflict) |

### Black Formatting
- **Line length**: 88 characters (configurable)
- **Quote style**: Double quotes preferred
- **Trailing commas**: Added automatically
- **Import sorting**: Use isort separately

### Import Organization (isort)
1. **Standard library** imports
2. **Third-party** imports  
3. **Local application** imports
4. **Blank lines** between groups

## ⚙️ Configuration Files

### pyproject.toml (Main Config)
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

### .pre-commit-config.yaml (Git Hooks)
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.12.1
    hooks:
      - id: black
  - repo: https://github.com/PyCQA/isort  
    rev: 5.13.2
    hooks:
      - id: isort
  - repo: https://github.com/PyCQA/autoflake
    rev: v2.2.1  
    hooks:
      - id: autoflake
        args: [--remove-all-unused-imports, --remove-unused-variables, --in-place]
```

## 🔧 VS Code Integration

### Settings (.vscode/settings.json)
```json
{
  "python.defaultInterpreterPath": ".venv/bin/python",
  "python.formatting.provider": "black", 
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "editor.rulers": [88],
  "files.trimTrailingWhitespace": true
}
```

### Recommended Extensions
- **Python** (ms-python.python)
- **Black Formatter** (ms-python.black-formatter)  
- **isort** (ms-python.isort)
- **Flake8** (ms-python.flake8)

## 📊 Quality Metrics

### Code Quality Checklist
- ✅ **No unused imports** (F401 errors)
- ✅ **No unused variables** (F841 errors)  
- ✅ **Properly formatted** (Black compliant)
- ✅ **Imports organized** (isort compliant)
- ✅ **Line length ≤ 88** characters
- ✅ **No trailing whitespace**
- ✅ **Type hints** where appropriate
- ✅ **No security issues** (Bandit clean)

### Before Committing
```bash
# Quick check
dev cleanup && dev lint

# Full verification  
make check  # Runs format + lint + test

# If all green, commit!
git add .
git commit -m "Your message"
```

## 🚨 Troubleshooting

### "Module not found" errors
```bash
# Install dev dependencies
pip install -e ".[dev]"
```

### "Command not found" errors
```bash
# Activate virtual environment
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/macOS
```

### Import errors after cleanup
```bash
# Check if imports were incorrectly removed
git diff HEAD~1 src/

# Restore if needed
git checkout HEAD~1 -- src/specific_file.py
```

### Pre-commit hooks failing
```bash
# Update hooks
pre-commit autoupdate

# Skip hooks temporarily
git commit --no-verify -m "WIP: debugging"
```

## 📚 Tool Documentation

- **Black**: https://black.readthedocs.io/
- **isort**: https://pycqa.github.io/isort/  
- **Flake8**: https://flake8.pycqa.org/
- **MyPy**: https://mypy.readthedocs.io/
- **Pre-commit**: https://pre-commit.com/
- **autoflake**: https://github.com/PyCQA/autoflake

## 🎯 Best Practices

1. **Run cleanup before commits**: `dev cleanup`
2. **Use pre-commit hooks**: Auto-quality on every commit
3. **Check CI/CD**: Ensure quality gates in pipelines  
4. **Team consistency**: Share configs in `pyproject.toml`
5. **Regular updates**: Keep tools updated for latest features

---

**💡 Pro Tip**: Set up VS Code to auto-format on save and organize imports automatically for the smoothest development experience!
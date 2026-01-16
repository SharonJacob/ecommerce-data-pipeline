#!/bin/bash
# Windows-friendly development scripts
# Equivalent to package.json scripts for PowerShell/CMD

@echo off

if "%1"=="help" goto help
if "%1"=="" goto help
if "%1"=="format" goto format
if "%1"=="lint" goto lint
if "%1"=="test" goto test
if "%1"=="cleanup" goto cleanup
if "%1"=="fix-imports" goto fix-imports
if "%1"=="generate-data" goto generate-data
if "%1"=="run-pipeline" goto run-pipeline
if "%1"=="clean" goto clean

:help
echo 🚀 E-Commerce Data Pipeline - Development Scripts
echo ==================================================
echo.
echo 📦 Setup:
echo   dev install         - Install development dependencies
echo   dev pre-commit      - Set up git hooks
echo.
echo 🔧 Code Quality (Python's ESLint/Prettier):
echo   dev format          - Format code with Black and isort
echo   dev lint            - Run linters (flake8, mypy, bandit)
echo   dev test            - Run tests with coverage
echo   dev cleanup         - Auto-fix ALL code issues (imports, format, etc)
echo   dev fix-imports     - Remove unused imports and variables only
echo.
echo 📊 Data Pipeline:
echo   dev generate-data   - Generate 1K rows of test data
echo   dev run-pipeline    - Run complete pipeline
echo   dev clean           - Clean up generated files
echo.
echo Example: dev format
goto end

:install
echo 📦 Installing development dependencies...
pip install -e ".[dev]"
echo ✅ Development environment ready!
goto end

:format
echo 🎨 Formatting code...
black src/ tests/ scripts/
isort src/ tests/ scripts/
echo ✅ Code formatted!
goto end

:lint
echo 🔍 Running linters...
flake8 src/ tests/ scripts/
black --check src/ tests/ scripts/
isort --check-only src/ tests/ scripts/
mypy src/
bandit -r src/
echo ✅ Linting complete!
goto end

:test
echo 🧪 Running tests...
pytest --cov=src --cov-report=term-missing
echo ✅ Tests complete!
goto end

:generate-data
echo 📊 Generating test data...
python scripts/generate_data.py --rows 1000 --output data/raw/test_data.csv
echo ✅ Test data generated!
goto end

:run-pipeline
echo 🚀 Running pipeline...
python src/main_pipeline.py --generate --rows 1000 --output data/output
echo ✅ Pipeline complete!
goto end

:clean
echo 🧹 Cleaning up...
rmdir /s /q __pycache__ 2>nul
rmdir /s /q .pytest_cache 2>nul
rmdir /s /q .mypy_cache 2>nul
rmdir /s /q data\raw 2>nul
rmdir /s /q data\processed 2>nul
rmdir /s /q data\output 2>nul
echo ✅ Cleanup complete!
goto end

:cleanup
echo 🧹 Running comprehensive code cleanup...
python scripts/cleanup_code.py
echo ✅ Code cleanup complete!
goto end

:fix-imports
echo 🧹 Removing unused imports and variables...
python -m autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
echo ✅ Unused imports removed!
goto end

:pre-commit
echo 🪝 Setting up git hooks...
pre-commit install
echo ✅ Git hooks installed!
goto end

:end
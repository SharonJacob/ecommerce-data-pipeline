# ==============================================================================
# E-COMMERCE DATA PIPELINE - DEVELOPMENT SCRIPTS
# Python equivalent of package.json scripts
# ==============================================================================

.PHONY: help install dev-install format lint test clean generate-data run-pipeline

# Default target
help:
	@echo "🚀 E-Commerce Data Pipeline Development Commands"
	@echo "=================================================="
	@echo ""
	@echo "📦 Setup Commands:"
	@echo "  make install      - Install production dependencies"
	@echo "  make dev-install  - Install development dependencies"
	@echo ""
	@echo "🔧 Code Quality (Python's ESLint/Prettier):"
	@echo "  make format       - Format code with Black & isort"
	@echo "  make lint         - Run all linters (flake8, mypy, bandit)"
	@echo "  make lint-fix     - Auto-fix linting issues"
	@echo "  make type-check   - Run type checking with mypy"
	@echo ""
	@echo "🧪 Testing:"
	@echo "  make test         - Run all tests with coverage"
	@echo "  make test-fast    - Run tests in parallel"
	@echo "  make test-watch   - Watch files and run tests"
	@echo ""
	@echo "📊 Data Pipeline Commands:"
	@echo "  make generate-data     - Generate synthetic test data"
	@echo "  make generate-large    - Generate 100M row dataset"
	@echo "  make run-pipeline      - Run full pipeline with test data"
	@echo "  make run-analytics     - Generate analytics only"
	@echo "  make run-ui            - Launch Streamlit UI"
	@echo "  make clean-data        - Clean up data files"
	@echo ""
	@echo "🧹 Maintenance:"
	@echo "  make clean        - Clean up cache and temp files"
	@echo "  make pre-commit   - Set up git hooks"
	@echo "  make docs         - Generate documentation"

# ==============================================================================
# SETUP COMMANDS
# ==============================================================================

install:
	@echo "📦 Installing production dependencies..."
	pip install -e .

dev-install: install
	@echo "🔧 Installing development dependencies..."
	pip install -e ".[dev]"
	@echo "✅ Development environment ready!"

# ==============================================================================
# CODE QUALITY (Python's ESLint/Prettier equivalents)
# ==============================================================================

format:
	@echo "🎨 Formatting code with Black and isort..."
	black src/ tests/ scripts/
	isort src/ tests/ scripts/
	@echo "✅ Code formatted!"

# Auto-fix imports and unused code (like ESLint --fix)
fix-imports:
	@echo "🧹 Removing unused imports and variables..."
	autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
	unimport --remove --source src/ tests/ scripts/
	@echo "✅ Unused imports and variables removed!"

# Check for unused code without fixing
check-unused:
	@echo "🔍 Checking for unused code..."
	autoflake --check --remove-all-unused-imports --remove-unused-variables --recursive src/ tests/ scripts/
	vulture src/ --min-confidence 80
	@echo "✅ Unused code check complete!"

lint:
	@echo "🔍 Running linters..."
	flake8 src/ tests/ scripts/
	black --check src/ tests/ scripts/
	isort --check-only src/ tests/ scripts/
	mypy src/
	bandit -r src/
	@echo "✅ Linting complete!"

lint-fix: fix-imports format
	@echo "🔧 Auto-fixing all linting issues..."
	autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
	@echo "✅ All linting issues fixed!"

type-check:
	@echo "🔍 Running type checks with mypy..."
	mypy src/
	@echo "✅ Type checking complete!"

# ==============================================================================
# TESTING
# ==============================================================================

test:
	@echo "🧪 Running tests with coverage..."
	pytest --cov=src --cov-report=term-missing --cov-report=html
	@echo "📊 Coverage report generated in htmlcov/"

test-fast:
	@echo "⚡ Running tests in parallel..."
	pytest -n auto

test-watch:
	@echo "👀 Watching for changes and running tests..."
	pytest-watch

# ==============================================================================
# DATA PIPELINE COMMANDS
# ==============================================================================

generate-data:
	@echo "📊 Generating synthetic test data (1K rows)..."
	python -m scripts.generate_data --rows 1000 --output data/raw/test_data.csv
	@echo "✅ Test data generated!"

generate-large:
	@echo "📊 Generating large synthetic dataset (100M rows)..."
	@echo "⚠️  This may take 10-15 minutes..."
	python -m scripts.generate_data --rows 100000000 --output data/raw/large_dataset.csv
	@echo "✅ Large dataset generated!"

run-pipeline:
	@echo "🚀 Running complete data pipeline..."
	python src/main_pipeline.py --generate --rows 10000 --output data/output
	@echo "✅ Pipeline complete! Check data/output/"

run-analytics:
	@echo "📈 Running analytics on existing clean data..."
	python -m scripts.run_analytics --input data/processed/cleaned_data.parquet
	@echo "✅ Analytics complete!"

run-ui:
	@echo "🖥️  Launching Streamlit UI..."
	python3 -m streamlit run src/ui/app.py

clean-data:
	@echo "🧹 Cleaning up data files..."
	rm -rf data/raw/* data/processed/* data/output/*
	@echo "✅ Data directories cleaned!"

# ==============================================================================
# MAINTENANCE
# ==============================================================================

clean:
	@echo "🧹 Cleaning cache and temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ htmlcov/ .coverage
	@echo "✅ Cleanup complete!"

pre-commit:
	@echo "🪝 Setting up git hooks..."
	pre-commit install
	@echo "✅ Git hooks installed!"

docs:
	@echo "📚 Generating documentation..."
	cd docs && sphinx-build -b html . _build/html
	@echo "📖 Documentation available in docs/_build/html/"

# ==============================================================================
# DEVELOPMENT WORKFLOW SHORTCUTS
# ==============================================================================

# Full quality check before commit
check: format lint test
	@echo "✅ All quality checks passed!"

# Quick development cycle
dev: format test
	@echo "🚀 Development cycle complete!"

# Production deployment prep
deploy: clean check
	@echo "🚀 Ready for deployment!"
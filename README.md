# E-Commerce Data Pipeline

A high-performance data processing pipeline built with Python, Polars, and DuckDB that generates, cleans, and analyzes synthetic e-commerce data.

## 🚀 Quick Start

```bash
# Clone the repository
git clone <repository-url>

# Verify Python 3.10+ is available
python --version    # Should show 3.10+
# If you see Python 2.x, try: python3 --version or py -3 --version

# Create virtual environment (use the command that showed Python 3.10+)
python -m venv .venv     # Linux/macOS with Python 3.10+
# python3 -m venv .venv   # If python command is Python 2.x
# py -3 -m venv .venv     # Windows

# Activate virtual environment
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Install project and dependencies
pip install -e .

# Quick test with 1,000 rows
python src/main_pipeline.py --generate --rows 1000 --output data/output

# Start Streamlit UI
streamlit run src/ui/app.py
```

## 📚 Documentation

- **[Setup Guide](SETUP.md)** - Installation, prerequisites, and environment setup
- **[Development Guide](DEVELOPMENT.md)** - Code quality, testing, and development workflow
- **[Architecture Guide](ARCHITECTURE.md)** - Project structure, components, and design
- **[Performance Guide](PERFORMANCE.md)** - Benchmarks, optimization, and scaling
- **[Deployment Guide](DEPLOYMENT.md)** - Production deployment, Docker, and cloud
- **[Troubleshooting Guide](TROUBLESHOOTING.md)** - Common issues and debugging

## 🛠️ Usage

### Command Line Interface

```bash
# Generate synthetic data
python src/main_pipeline.py --generate --rows 10000

# Process existing data
python src/main_pipeline.py --input data/raw/existing_data.csv

# Full pipeline with analytics
python src/main_pipeline.py --generate --rows 50000 --clean --analyze

# Custom output location
python src/main_pipeline.py --generate --rows 1000 --output data/custom_output
```

### Web Interface

Launch the Streamlit UI for interactive data processing:

```bash
streamlit run src/ui/app.py
```

The web interface provides a 4-step workflow:
- **Step 1**: Generate synthetic data
- **Step 2**: Upload existing data (optional)
- **Step 3**: Clean and validate data
- **Step 4**: Run analytics and view results

## ⚙️ Configuration

Basic configuration options:

```python
# Performance settings
CHUNK_SIZE = 50000          # Processing batch size
MEMORY_LIMIT_GB = 4         # Memory usage limit

# Data generation settings
MIN_PRICE = 10.0           # Minimum product price
MAX_PRICE = 500.0          # Maximum product price

# Analytics settings
TOP_N_PRODUCTS = 10        # Top products to analyze
ANOMALY_THRESHOLD = 3.0    # Outlier detection threshold
```

### Alternative Installation Methods

```bash
# Modern approach (recommended)
pip install -e .                    # Core dependencies only
pip install -e ".[dev]"              # With development tools
```

See [Setup Guide](SETUP.md) for detailed configuration options.

## 📊 Quick Performance Overview

| Dataset Size | Processing Time | Memory Usage |
|-------------|----------------|--------------|
| 1K rows     | 2-3 seconds    | ~100MB      |
| 10K rows    | 5-8 seconds    | ~150MB      |
| 100K rows   | 15-25 seconds  | ~300MB      |
| 1M rows     | 2-4 minutes    | ~1.2GB      |

See [Performance Guide](PERFORMANCE.md) for detailed benchmarks and optimization strategies.

## 📈 Sample Analytics Output

The pipeline generates comprehensive analytics including:

- **Monthly sales trends** and revenue analysis
- **Category performance** across product lines
- **Regional analysis** with geographic insights
- **Top product rankings** by revenue and units
- **Anomaly detection** for unusual transactions
- **Data quality reports** with cleanup statistics

Sample outputs are saved to `data/output/` with detailed CSV files and JSON statistics.

## 🔧 Development

### Quick Development Setup

```bash
# Install project with development dependencies
pip install -e ".[dev]"

# Set up pre-commit hooks
pre-commit install

# Run quality checks
black src/ tests/      # Format code
flake8 src/ tests/     # Lint code
pytest tests/ -v       # Run tests
```

See [Development Guide](DEVELOPMENT.md) for comprehensive development workflow and best practices.

## 🐛 Common Issues

**Memory errors with large datasets?** Reduce chunk size or increase available memory.

**Permission errors?** Check file permissions on data directories.

**Module not found?** Ensure virtual environment is active and dependencies installed.

**Streamlit issues?** Clear cache with `streamlit cache clear` or try different port.

See [Troubleshooting Guide](TROUBLESHOOTING.md) for detailed solutions to common issues.

## 🚀 Production Deployment

### Docker Quick Start
```bash
docker build -t ecommerce-pipeline .
docker run -v $(pwd)/data:/app/data ecommerce-pipeline
```

### Cloud Deployment
- **AWS**: ECS, EC2, or Lambda deployment options
- **GCP**: Cloud Run or Kubernetes Engine
- **Azure**: Container Instances or AKS

See [Deployment Guide](DEPLOYMENT.md) for comprehensive production deployment strategies.

## 📦 Core Dependencies

- **[Polars](https://pola.rs/)** - High-performance DataFrames
- **[DuckDB](https://duckdb.org/)** - In-memory analytics database
- **[Streamlit](https://streamlit.io/)** - Web UI framework
- **[Faker](https://faker.readthedocs.io/)** - Synthetic data generation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [Development Guide](DEVELOPMENT.md) for detailed contribution guidelines.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Project Status**: ✅ Production Ready | **Last Updated**: November 2024 | **Version**: 1.0.0

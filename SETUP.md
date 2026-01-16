# Project Setup Guide

Complete setup instructions for the E-Commerce Data Engineering Pipeline.

## 🔧 Prerequisites

- **Python 3.10+**
- **8GB+ RAM** recommended for large datasets
- **Windows/Linux/macOS** supported
- **Git** for version control

## 📦 Installation

### 1. Clone and Setup Environment

```bash
cd assignment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate     # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Verify Installation

```bash
python simple_test.py
```

Expected output:
```
✅ Core packages imported successfully
✅ All critical components are working!
Ready to run the full pipeline!
```

## 🚀 First Run

### Quick Test (1,000 rows)
```bash
python src/main_pipeline.py --generate --rows 1000
```

### Launch UI
```bash
streamlit run src/ui/app.py
```
Access at: http://localhost:8501

## 📁 Directory Structure

After setup, your directory should look like:
```
assignment/
├── .venv/                  # Virtual environment
├── data/
│   ├── raw/               # Input data files
│   ├── processed/         # Cleaned data
│   └── output/           # Analytics results
├── src/                   # Source code
├── requirements.txt       # Dependencies
└── README.md             # Main documentation
```

## ⚙️ Configuration

### Environment Variables (Optional)
```bash
# Set chunk size for large datasets
export CHUNK_SIZE=50000

# Set log level
export LOG_LEVEL=INFO
```

### Configuration File
Edit `src/utils/config.py` for pipeline settings:
```python
config = {
    'chunk_size': 100000,
    'log_level': 'INFO',
    'random_seed': 42,
    'max_memory_usage_gb': 8,
    'compression': 'snappy'
}
```

## 🧪 Validation

### Run All Tests
```bash
python test_pipeline.py
```

### Check Data Quality
```bash
python verify_data_quality.py
```

### Performance Benchmark
```bash
python src/utils/monitoring.py
```

## 🔍 Troubleshooting Setup

### Common Issues

**Import Errors**
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

**Memory Issues**
```bash
# Reduce default chunk size
export CHUNK_SIZE=25000
```

**Virtual Environment Issues**
```bash
# Recreate environment
rm -rf .venv
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows Path Issues**
```bash
# Use forward slashes in paths
python src/main_pipeline.py --input "data/my_file.csv"
```

## 📋 System Requirements

### Minimum Requirements
- Python 3.10+
- 4GB RAM
- 1GB disk space
- Single-core CPU

### Recommended for Large Datasets (100M+ rows)
- Python 3.11+
- 16GB+ RAM
- 10GB+ disk space
- Multi-core CPU
- SSD storage

## 🌐 IDE Setup

### VS Code
Recommended extensions:
- Python
- Pylance
- Black Formatter
- GitLens

### PyCharm
Configure interpreter:
1. File → Settings → Project → Python Interpreter
2. Add → Existing Environment
3. Select `.venv/bin/python` (Linux/Mac) or `.venv/Scripts/python.exe` (Windows)

## ✅ Setup Checklist

- [ ] Python 3.10+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed from requirements.txt
- [ ] Simple test passes
- [ ] Can generate sample data
- [ ] UI launches successfully
- [ ] Basic pipeline run completes

## 🆘 Getting Help

If setup fails:
1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Verify Python version: `python --version`
3. Check virtual environment: `which python` (should show .venv path)
4. Review error messages carefully
5. Try the minimal test: `python simple_test.py`

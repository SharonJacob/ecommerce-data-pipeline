# Troubleshooting Guide

Common issues, debugging steps, and solutions for the E-Commerce Data Pipeline.

## 🚨 Common Issues

### Installation & Setup Problems

#### Python Version Issues
**Problem**: `ModuleNotFoundError` or compatibility errors
```bash
Error: This package requires Python >=3.10
```

**Solutions**:
```bash
# Check Python version
python --version

# Use specific Python version
python3.10 -m venv .venv
python3.11 -m venv .venv

# Update Python on Windows
winget install Python.Python.3.11

# Update Python on macOS
brew install python@3.11

# Update Python on Ubuntu
sudo apt update && sudo apt install python3.11
```

#### Virtual Environment Issues
**Problem**: Commands not found or wrong Python version

**Solutions**:
```bash
# Recreate virtual environment
rm -rf .venv
python -m venv .venv

# Activate properly (Windows)
.venv\Scripts\activate

# Activate properly (Linux/macOS)
source .venv/bin/activate

# Verify activation
which python  # Should show .venv path
python --version  # Should show correct version
```

#### Dependency Installation Failures
**Problem**: `pip install -r requirements.txt` fails

**Solutions**:
```bash
# Update pip first
python -m pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v

# Install without cache
pip install -r requirements.txt --no-cache-dir

# Install with force reinstall
pip install -r requirements.txt --force-reinstall

# For Windows C++ compiler issues
pip install --only-binary=all -r requirements.txt
```

### Memory & Performance Issues

#### Out of Memory Errors
**Problem**: `MemoryError` or system becomes unresponsive

**Symptoms**:
```
MemoryError: Unable to allocate 8.00 GiB for an array
System memory usage: 98%
```

**Solutions**:
```bash
# Reduce chunk size
export CHUNK_SIZE=25000
python src/main_pipeline.py --chunk-size 25000

# Limit memory usage in code
export MEMORY_LIMIT_GB=4

# Monitor memory usage
python src/utils/monitoring.py --profile-memory
```

**Configuration adjustments**:
```python
# In src/utils/config.py
config = {
    'chunk_size': 25000,  # Reduced from 100000
    'max_memory_usage_gb': 4,  # Set based on available RAM
    'lazy_loading': True,
    'compression': 'snappy'  # Reduce memory footprint
}
```

#### Slow Performance
**Problem**: Pipeline takes much longer than expected

**Debugging steps**:
```bash
# Check system resources
htop  # Linux/macOS
Get-Process | Sort-Object CPU -Descending | Select-Object -First 10  # Windows

# Profile Python performance
python -m cProfile -s cumtime src/main_pipeline.py --rows 1000

# Monitor I/O
iotop  # Linux
```

**Common causes & solutions**:
```bash
# Using HDD instead of SSD
# Solution: Move temp directory to SSD
export TEMP_DIR=/path/to/ssd

# CSV instead of Parquet
# Solution: Convert to Parquet first
python src/ingestion/data_loader.py --convert-to-parquet input.csv

# Large chunk size on low memory
# Solution: Reduce chunk size
export CHUNK_SIZE=50000
```

### Data Processing Errors

#### File Not Found Errors
**Problem**: Input files cannot be located

**Common errors**:
```
FileNotFoundError: [Errno 2] No such file or directory: 'data/raw/file.csv'
```

**Solutions**:
```bash
# Check current directory
pwd

# Verify file exists
ls -la data/raw/
dir data\raw\  # Windows

# Use absolute paths
python src/main_pipeline.py --input "/full/path/to/file.csv"

# Create missing directories
mkdir -p data/raw data/processed data/output
```

#### CSV Parsing Errors
**Problem**: Malformed CSV data causes parsing failures

**Common errors**:
```
ParserError: Error tokenizing data. C error: Expected 5 fields, saw 7
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**Solutions**:
```python
# Try different encodings
df = pl.read_csv("file.csv", encoding="latin-1")
df = pl.read_csv("file.csv", encoding="cp1252")

# Handle malformed CSV
df = pl.read_csv("file.csv", ignore_errors=True)

# Specify quote character
df = pl.read_csv("file.csv", quote_char='"')

# Skip problematic rows
df = pl.read_csv("file.csv", skip_rows_after_header=1)
```

#### Data Type Conversion Errors
**Problem**: Cannot convert data to expected types

**Common errors**:
```
ComputeError: cannot cast 'Object' type
ValueError: cannot convert string to float
```

**Solutions**:
```python
# Handle mixed types
df = df.with_columns([
    pl.col("price").str.replace("[^0-9.]", "").cast(pl.Float64, strict=False),
    pl.col("quantity").str.extract(r"(\d+)").cast(pl.Int64, strict=False)
])

# Use try_cast for error handling
df = df.with_columns([
    pl.col("date").str.to_date("%Y-%m-%d", strict=False)
])
```

### Database & Analytics Issues

#### DuckDB Connection Errors
**Problem**: Cannot initialize or connect to DuckDB

**Solutions**:
```python
# Install/reinstall DuckDB
pip install --upgrade duckdb

# Handle connection errors
import duckdb
try:
    conn = duckdb.connect()
except Exception as e:
    print(f"DuckDB error: {e}")
    conn = duckdb.connect(":memory:")  # Fallback to in-memory
```

#### SQL Query Failures
**Problem**: Analytics queries fail

**Common errors**:
```
Binder Error: Referenced column "unit_price" not found
Syntax Error: syntax error at or near "SELECT"
```

**Solutions**:
```python
# Check column names
print("Available columns:", df.columns)

# Verify table registration
conn.execute("DESCRIBE sales_data")

# Use proper quoting
query = '''
SELECT "product_name", SUM("revenue") as total_revenue
FROM sales_data
GROUP BY "product_name"
'''
```

### UI & Streamlit Issues

#### Streamlit Won't Start
**Problem**: UI doesn't launch or shows errors

**Solutions**:
```bash
# Check Streamlit installation
streamlit --version

# Reinstall Streamlit
pip install --upgrade streamlit

# Check port availability
netstat -an | grep 8501  # Linux/macOS
netstat -an | findstr 8501  # Windows

# Use different port
streamlit run src/ui/app.py --server.port 8502
```

#### UI Freezes or Crashes
**Problem**: Streamlit becomes unresponsive

**Solutions**:
```bash
# Kill running Streamlit processes
pkill -f streamlit  # Linux/macOS
taskkill /F /IM streamlit.exe  # Windows

# Clear Streamlit cache
rm -rf ~/.streamlit/  # Linux/macOS
rmdir /s %userprofile%\.streamlit\  # Windows

# Run with debug mode
streamlit run src/ui/app.py --logger.level debug
```

#### Session State Issues
**Problem**: Data disappears or UI state is inconsistent

**Solutions**:
```python
# Clear session state
if st.button("Reset"):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

# Check session state
if "analytics_data" not in st.session_state:
    st.warning("No analytics data found. Please run analytics first.")
```

## 🔍 Debugging Techniques

### Enable Verbose Logging
```python
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Memory Profiling
```bash
# Install memory profiler
pip install memory-profiler

# Profile memory usage
python -m memory_profiler src/main_pipeline.py

# Line-by-line profiling
@profile
def problematic_function():
    # Your code here
    pass
```

### Performance Profiling
```bash
# CPU profiling
python -m cProfile -o profile.stats src/main_pipeline.py

# Analyze profile
python -c "import pstats; pstats.Stats('profile.stats').sort_stats('cumulative').print_stats(20)"
```

### Data Validation
```python
# Check data quality
def validate_dataframe(df: pl.DataFrame, name: str = "DataFrame"):
    print(f"\n=== {name} Validation ===")
    print(f"Shape: {df.height} rows × {df.width} columns")
    print(f"Columns: {df.columns}")
    print(f"Null counts: {df.null_count()}")
    print(f"Data types: {df.dtypes}")

    # Check for common issues
    if df.height == 0:
        print("⚠️  WARNING: DataFrame is empty!")

    for col in df.columns:
        if df[col].null_count() == df.height:
            print(f"⚠️  WARNING: Column '{col}' is entirely null!")
```

## 🛠️ Diagnostic Commands

### System Information
```bash
# Python environment info
python --version
pip list | grep -E "(polars|duckdb|streamlit|pandas)"

# System resources
free -h  # Linux
top  # Linux/macOS
Get-ComputerInfo | Select-Object TotalPhysicalMemory  # Windows

# Disk space
df -h  # Linux/macOS
Get-WmiObject -Class Win32_LogicalDisk | Select-Object Size,FreeSpace  # Windows
```

### Pipeline Diagnostics
```bash
# Test basic functionality
python simple_test.py

# Test with minimal data
python src/main_pipeline.py --generate --rows 100

# Test individual components
python -c "from src.cleaning.data_cleaner import DataCleaner; print('Cleaner OK')"
python -c "from src.transformations.analytics import DataTransformer; print('Analytics OK')"

# Check data files
python -c "import polars as pl; print(pl.read_csv('data/raw/test.csv').shape)"
```

### Network & Connectivity
```bash
# Test internet connectivity (for package installation)
ping google.com  # Linux/macOS
ping 8.8.8.8  # Windows

# Check proxy settings
echo $HTTP_PROXY $HTTPS_PROXY  # Linux/macOS
echo $env:HTTP_PROXY $env:HTTPS_PROXY  # Windows PowerShell
```

## 📋 Error Code Reference

### Common Exit Codes
| Code | Meaning | Common Cause |
|------|---------|--------------|
| 0 | Success | Normal completion |
| 1 | General error | File not found, invalid arguments |
| 2 | Misuse of shell | Wrong command syntax |
| 126 | Permission denied | File not executable |
| 127 | Command not found | Missing dependencies |
| 130 | Script terminated by Ctrl+C | User interruption |

### Python Exception Types
| Exception | Common Cause | Solution |
|-----------|--------------|----------|
| `ModuleNotFoundError` | Missing dependency | `pip install package_name` |
| `FileNotFoundError` | Missing file | Check file path |
| `MemoryError` | Insufficient RAM | Reduce chunk size |
| `ValueError` | Invalid data | Check input data format |
| `TypeError` | Wrong data type | Check data type conversion |
| `KeyError` | Missing column | Verify column names |

## 🆘 Getting Help

### Self-Diagnosis Checklist
- [ ] Python version ≥ 3.10
- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] Sufficient disk space (3x data size)
- [ ] Sufficient RAM (2x data size)
- [ ] Input files exist and are readable
- [ ] Output directories exist or can be created

### Reporting Issues

When reporting problems, include:

1. **Environment information**:
   ```bash
   python --version
   pip freeze > requirements_current.txt
   ```

2. **Error messages**: Full stack trace
3. **Minimal reproduction case**: Smallest failing example
4. **System information**: OS, RAM, storage type
5. **Steps to reproduce**: Exact commands run

### Useful Commands for Issue Reports
```bash
# Generate system info
python -c "
import sys, platform, psutil
print(f'Python: {sys.version}')
print(f'Platform: {platform.platform()}')
print(f'RAM: {psutil.virtual_memory().total // (1024**3)}GB')
print(f'CPU: {psutil.cpu_count()} cores')
"

# Check file permissions
ls -la data/  # Linux/macOS
icacls data\  # Windows

# Test minimal case
python -c "import polars as pl; print(pl.DataFrame({'x': [1,2,3]}))"
```

### Emergency Recovery

If the system is completely broken:
```bash
# Nuclear option - complete reset
rm -rf .venv
rm -rf data/processed/* data/output/*
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python simple_test.py
```

This should resolve most common issues and get you back to a working state.

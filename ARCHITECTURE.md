# Architecture Guide

Technical design, components, and project structure overview.

## 🏗️ System Architecture

The E-Commerce Data Pipeline follows a modular, layered architecture designed for scalability and maintainability.

```
┌─────────────────────────────────────────────────────────────┐
│                    UI Layer (Streamlit)                     │
├─────────────────────────────────────────────────────────────┤
│                  Pipeline Orchestrator                      │
│                  (main_pipeline.py)                         │
├─────────────────────────────────────────────────────────────┤
│  Data Generation │   Ingestion   │  Cleaning  │ Analytics   │
│  (Synthetic)     │   (CSV/Parquet) │ (Quality) │ (DuckDB)   │
├─────────────────────────────────────────────────────────────┤
│              Utilities & Configuration                      │
│           (Logging, Monitoring, Config)                     │
├─────────────────────────────────────────────────────────────┤
│                    Storage Layer                            │
│            (Raw → Processed → Output)                       │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Directory Structure

```
ecommerce-data-pipeline/
├── src/                        # Source code
│   ├── data_generation/        # Synthetic data creation
│   │   └── synthetic_data.py   # EcommerceDataGenerator
│   ├── ingestion/              # Data loading and conversion
│   │   └── data_loader.py      # DataIngestionPipeline
│   ├── cleaning/               # Data quality enhancement
│   │   └── data_cleaner.py     # DataCleaner
│   ├── transformations/        # Analytics generation
│   │   └── analytics.py        # DataTransformer
│   ├── ui/                     # Streamlit interface
│   │   ├── app.py              # Main UI application
│   │   └── README.md           # UI documentation
│   ├── utils/                  # Shared utilities
│   │   ├── config.py           # Configuration management
│   │   ├── logger.py           # Logging setup
│   │   └── monitoring.py       # Performance monitoring
│   └── main_pipeline.py        # Pipeline orchestrator
├── data/                       # Data storage
│   ├── raw/                   # Input data files
│   ├── processed/             # Cleaned data
│   └── output/               # Final analytics
├── tests/                     # Test suite
├── scripts/                   # Utility scripts
└── config/                    # Configuration files
```

## 🧩 Core Components

### 1. Data Generation (`EcommerceDataGenerator`)

**Purpose**: Creates realistic, messy e-commerce test data
**Location**: `src/data_generation/synthetic_data.py`

```python
class EcommerceDataGenerator:
    def generate_messy_ecommerce_data(n_rows: int) -> pl.DataFrame
    def introduce_quality_issues(df: pl.DataFrame) -> pl.DataFrame
```

**Key Features**:
- Configurable row generation (100 to 100M+ rows)
- Realistic product catalogs and categories
- Introduces common data quality issues:
  - Inconsistent formatting
  - Typos and spelling errors
  - Null values and outliers
  - Invalid dates and numbers

**Data Quality Issues Introduced**:
- Order IDs: Format variations, duplicates
- Product Names: Case variations, typos
- Categories: Spelling errors, inconsistencies
- Quantities: String numbers, negative values
- Prices: Decimal errors, extreme outliers
- Regions: Abbreviations, formatting issues
- Dates: Multiple formats, invalid dates

### 2. Data Ingestion (`DataIngestionPipeline`)

**Purpose**: Memory-efficient loading and format conversion
**Location**: `src/ingestion/data_loader.py`

```python
class DataIngestionPipeline:
    def load_csv_chunked(file_path: str) -> Iterator[pl.DataFrame]
    def convert_to_parquet(input_path: str, output_path: str) -> Dict
```

**Key Features**:
- Chunked processing for large files (configurable chunk size)
- CSV → Parquet conversion for 5-10x performance improvement
- Memory-efficient streaming processing
- Progress tracking and statistics
- Graceful error handling for corrupt data

**Performance Optimizations**:
- Lazy loading with Polars
- Configurable chunk sizes (default: 100K rows)
- Columnar storage format (Parquet)
- Snappy compression

### 3. Data Cleaning (`DataCleaner`)

**Purpose**: Automated data quality enhancement
**Location**: `src/cleaning/data_cleaner.py`

```python
class DataCleaner:
    def clean_all(df: pl.DataFrame) -> pl.DataFrame
    def get_cleaning_stats() -> Dict[str, Any]
```

**Cleaning Operations**:
1. **Order ID Standardization**: Consistent format patterns
2. **Product Name Normalization**: Case standardization, typo correction
3. **Category Standardization**: Fuzzy matching for typos
4. **Quantity Validation**: Parse string numbers, handle negatives
5. **Price Validation**: Decimal fixing, outlier detection
6. **Region Standardization**: Consistent naming conventions
7. **Date Parsing**: Multiple format support, invalid date handling
8. **Revenue Recalculation**: Consistent formula application

**Quality Metrics**:
- Completeness: % non-null values
- Validity: % values passing validation
- Consistency: % standardized formats
- Accuracy: % correctly parsed fields

### 4. Analytics Engine (`DataTransformer`)

**Purpose**: High-performance analytical dataset generation
**Location**: `src/transformations/analytics.py`

```python
class DataTransformer:
    def generate_all_analytics(df: pl.DataFrame) -> Dict[str, Any]
    def save_analytics_to_files(analytics: Dict, output_dir: str)
```

**Analytics Generated**:
1. **Monthly Sales Summary**: Time series aggregations
2. **Top Products Analysis**: Revenue and volume leaders
3. **Anomaly Detection**: Statistical outliers (>3σ)
4. **Category Performance**: Product category breakdown
5. **Regional Analysis**: Geographic performance metrics

**Technology Stack**:
- **DuckDB**: In-memory SQL analytics engine
- **Polars**: High-performance DataFrames
- **Arrow**: Columnar data interchange

### 5. Pipeline Orchestrator (`main_pipeline.py`)

**Purpose**: Coordinates end-to-end pipeline execution
**Location**: `src/main_pipeline.py`

**Execution Flow**:
1. Configuration loading and validation
2. Data generation (if requested) or ingestion
3. Data cleaning and quality validation
4. Analytics generation and export
5. Performance monitoring and reporting

**Command Line Interface**:
```bash
python src/main_pipeline.py [OPTIONS]

Options:
  --generate          Generate synthetic data
  --input PATH        Input CSV file path
  --rows INTEGER      Number of rows to generate
  --output PATH       Output directory
  --chunk-size INT    Processing chunk size
```

### 6. User Interface (`Streamlit App`)

**Purpose**: Interactive web interface for pipeline operations
**Location**: `src/ui/app.py`

**Features**:
- Step-by-step pipeline execution
- Real-time progress tracking
- Interactive analytics dashboards
- File upload and download
- Configuration management

**UI Workflow**:
1. **Generate Raw Data**: Synthetic data creation
2. **Upload Raw Data**: File import (optional)
3. **Clean Data**: Quality enhancement
4. **Generate Analytics**: Dashboard creation

## 🔄 Data Flow

```
Raw Data (CSV)
     ↓
┌─────────────────┐
│ Data Generation │ (Optional - synthetic data)
│ or Ingestion    │
└─────────────────┘
     ↓
┌─────────────────┐
│ Data Cleaning   │ (Quality enhancement)
│ & Validation    │
└─────────────────┘
     ↓
┌─────────────────┐
│ Data Transform  │ (Analytics generation)
│ & Analytics     │
└─────────────────┘
     ↓
Analytics Output
(CSV + Visualizations)
```

## ⚙️ Configuration Architecture

### Configuration Hierarchy
1. **Default Values**: Hard-coded in modules
2. **Config Files**: `src/utils/config.py`
3. **Environment Variables**: Runtime overrides
4. **Command Line Args**: Execution-time parameters

### Configuration Files
```python
# src/utils/config.py
config = {
    'chunk_size': 100000,
    'log_level': 'INFO',
    'random_seed': 42,
    'max_memory_usage_gb': 8,
    'compression': 'snappy',
    'parallel_processing': True
}
```

## 🔍 Monitoring & Observability

### Logging Architecture
- **Structured logging**: JSON format for parsing
- **Log levels**: DEBUG, INFO, WARNING, ERROR
- **Log rotation**: Automatic file rotation
- **Performance metrics**: Processing rates and memory usage

### Monitoring Points
1. **Data ingestion rates**: Rows/second
2. **Memory usage**: Peak and average consumption
3. **Processing times**: Per-step and end-to-end
4. **Data quality metrics**: Before/after cleaning
5. **Error rates**: Failed operations and retries

## 🧪 Testing Architecture

### Test Structure
```
tests/
├── unit/                   # Component unit tests
├── integration/            # Cross-component tests
├── performance/            # Benchmark tests
└── data/                  # Test datasets
```

### Test Categories
- **Unit Tests**: Individual component testing
- **Integration Tests**: Full pipeline validation
- **Performance Tests**: Scalability benchmarks
- **Data Quality Tests**: Validation rule verification

## 🚀 Scalability Design

### Horizontal Scaling
- **Chunk-based processing**: Configurable memory usage
- **Stateless components**: Easy to parallelize
- **Modular design**: Independent scaling of components

### Vertical Scaling
- **Memory optimization**: Lazy loading and streaming
- **CPU utilization**: Multi-threading where beneficial
- **I/O optimization**: Efficient file formats (Parquet)

### Cloud Deployment Considerations
- **Containerized components**: Docker-ready architecture
- **External storage**: S3/blob storage integration
- **Queue-based processing**: Asynchronous job processing
- **Auto-scaling**: Dynamic resource allocation

## 🔒 Security Architecture

### Data Protection
- **Input validation**: SQL injection prevention
- **File path sanitization**: Directory traversal protection
- **Memory management**: Sensitive data clearing

### Access Control
- **Configuration isolation**: Separate dev/prod configs
- **Audit logging**: Operation tracking
- **Error handling**: Information disclosure prevention

## 📊 Performance Characteristics

### Memory Usage Patterns
- **Base memory**: ~500MB for core components
- **Per 100K rows**: ~100-200MB additional
- **Peak usage**: During analytics generation
- **Cleanup**: Automatic garbage collection

### CPU Utilization
- **Data generation**: CPU-intensive
- **Data cleaning**: Moderate CPU usage
- **Analytics**: High CPU during DuckDB operations
- **I/O operations**: Low CPU, high I/O wait

### Storage Requirements
- **Raw data**: Original CSV size
- **Cleaned data**: 50-70% of raw size (Parquet compression)
- **Analytics**: <1% of original size
- **Temporary files**: 2-3x input size during processing

This architecture enables efficient processing of large datasets while maintaining code quality and operational simplicity.

# UI Module

This folder contains a simple Streamlit-based UI for running the e-commerce data pipeline.

## Run the UI

```bash
pip install -r requirements.txt
streamlit run src/ui/app.py
```

## Features

1. Generate raw data (synthetic data generator)
2. Upload raw data (CSV or Parquet)
3. Clean data (outputs Parquet)
4. Generate analytics (exports CSV + Parquet)

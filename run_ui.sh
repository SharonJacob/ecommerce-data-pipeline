#!/bin/bash
# Run the Streamlit UI for the e-commerce data pipeline

cd "$(dirname "$0")"
python3 -m streamlit run src/ui/app.py

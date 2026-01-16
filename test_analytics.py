import sys
from pathlib import Path

import polars as pl

# Add src directory to Python path for imports
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from transformations.analytics import DataTransformer  # noqa: E402

print("Testing analytics generation...")

# Load the test data
test_data_path = Path("data/processed/test_cleaned_data.parquet")
if not test_data_path.exists():
    print(f"Test data not found at {test_data_path}")
    print("Run 'python create_test_data.py' first")
    exit(1)

# Load test data
test_data = pl.read_parquet(test_data_path)
print(f"Loaded test data: {test_data.height} rows, {test_data.width} columns")
print(f"Columns: {test_data.columns}")

# Generate analytics
transformer = DataTransformer()
analytics = transformer.generate_all_analytics(test_data)

print(f"\nGenerated analytics with keys: {list(analytics.keys())}")

for key, value in analytics.items():
    if hasattr(value, "items"):  # It's a dictionary (like top_products)
        print(f"{key}:")
        for subkey, subvalue in value.items():
            print(f"  {subkey}: {subvalue.height} rows")
    else:  # It's a DataFrame
        print(f"{key}: {value.height} rows")

# Test monthly summary specifically
monthly = analytics["monthly_sales_summary"]
print(f"\nMonthly summary columns: {monthly.columns}")
print("Monthly summary data:")
print(monthly.to_pandas())

transformer.close_connection()
print("\nAnalytics test completed successfully!")

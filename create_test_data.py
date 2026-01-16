from pathlib import Path

import polars as pl

# Create a simple test dataset for analytics UI testing
test_data = pl.DataFrame(
    {
        "order_id": [f"ORD-{i:06d}" for i in range(1000, 1100)],
        "product_name": [
            "iPhone 14",
            "MacBook Pro",
            "AirPods Pro",
            "iPad Air",
            "Apple Watch",
        ]
        * 20,
        "category": ["Electronics", "Computers", "Audio", "Tablets", "Wearables"] * 20,
        "quantity": list(range(1, 101)),
        "unit_price": [999.99, 1299.99, 249.99, 599.99, 399.99] * 20,
        "discount_percent": [0, 5, 10, 15, 20] * 20,
        "region": ["North", "South", "East", "West", "Central"] * 20,
        "sale_date": [
            "2024-01-15",
            "2024-02-15",
            "2024-03-15",
            "2024-04-15",
            "2024-05-15",
        ]
        * 20,
    }
)

# Convert sale_date to proper date type
test_data = test_data.with_columns(
    [
        pl.col("sale_date").str.to_date("%Y-%m-%d"),
        (
            pl.col("unit_price")
            * pl.col("quantity")
            * (1 - pl.col("discount_percent") / 100)
        ).alias("revenue"),
    ]
)

print(f"Created test dataset: {test_data.height} rows, {test_data.width} columns")
print("Columns:", test_data.columns)
print("\nFirst 5 rows:")
print(test_data.head())

# Save as cleaned data
output_path = Path("data/processed/test_cleaned_data.parquet")
output_path.parent.mkdir(parents=True, exist_ok=True)
test_data.write_parquet(output_path, compression="snappy")
print(f"\nSaved test data to: {output_path}")

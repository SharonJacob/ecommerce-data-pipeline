#!/usr/bin/env python3
"""
Data Cleaning Script

Equivalent to 'npm run clean-data'
Cleans raw data and saves processed version.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import polars as pl

from cleaning.data_cleaner import DataCleaner


def main():
    parser = argparse.ArgumentParser(description="Clean raw data")
    parser.add_argument("--input", type=str, required=True, help="Input raw data file")
    parser.add_argument(
        "--output",
        type=str,
        default="data/processed/cleaned_data.parquet",
        help="Output file path",
    )

    args = parser.parse_args()

    if not Path(args.input).exists():
        print(f"❌ Input file not found: {args.input}")
        sys.exit(1)

    print(f"🧹 Cleaning data from: {args.input}")

    # Load data
    if args.input.endswith(".parquet"):
        data = pl.read_parquet(args.input)
    else:
        data = pl.read_csv(args.input)

    print(f"📥 Loaded {data.height:,} rows with {data.width} columns")

    # Clean data
    cleaner = DataCleaner()
    cleaned_data = cleaner.clean_all(data)

    # Create output directory
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    # Save cleaned data
    cleaned_data.write_parquet(args.output, compression="snappy")

    print(f"✅ Cleaning complete!")
    print(f"📤 Cleaned {cleaned_data.height:,} rows")
    print(f"💾 Saved to: {args.output}")
    print(f"📊 File size: {Path(args.output).stat().st_size / (1024*1024):.1f} MB")

    # Print cleaning stats
    stats = cleaner.get_cleaning_stats()
    if stats:
        print("\n📋 Cleaning Statistics:")
        for key, value in stats.items():
            print(f"  📊 {key}: {value}")


if __name__ == "__main__":
    main()

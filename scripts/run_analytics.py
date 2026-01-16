#!/usr/bin/env python3
"""
Analytics Runner Script

Equivalent to 'npm run analytics'
Runs analytics on existing cleaned data.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import polars as pl

from transformations.analytics import DataTransformer


def main():
    parser = argparse.ArgumentParser(description="Run analytics on cleaned data")
    parser.add_argument(
        "--input", type=str, required=True, help="Input cleaned data file"
    )
    parser.add_argument(
        "--output", type=str, default="data/output", help="Output directory"
    )

    args = parser.parse_args()

    if not Path(args.input).exists():
        print(f"❌ Input file not found: {args.input}")
        sys.exit(1)

    print(f"📊 Loading data from: {args.input}")

    # Load data
    if args.input.endswith(".parquet"):
        data = pl.read_parquet(args.input)
    else:
        data = pl.read_csv(args.input)

    print(f"✅ Loaded {data.height:,} rows with {data.width} columns")

    # Run analytics
    transformer = DataTransformer()
    analytics = transformer.generate_all_analytics(data)

    # Save results
    transformer.save_analytics_to_files(analytics, args.output)

    print(f"✅ Analytics complete! Results saved to: {args.output}")
    print(f"📈 Generated {len(analytics)} analytical datasets")

    # Print summary
    print("\n📊 Analytics Summary:")
    for name, dataset in analytics.items():
        if isinstance(dataset, dict):
            for sub_name, sub_data in dataset.items():
                print(f"  📋 {name}_{sub_name}: {sub_data.height} rows")
        else:
            print(f"  📋 {name}: {dataset.height} rows")


if __name__ == "__main__":
    main()

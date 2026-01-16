#!/usr/bin/env python3
"""
Data Generation Script

Equivalent to 'npm run generate-data'
Generates synthetic e-commerce data for testing.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data_generation.synthetic_data import EcommerceDataGenerator


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic e-commerce data")
    parser.add_argument(
        "--rows", type=int, default=1000, help="Number of rows to generate"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/raw/synthetic_data.csv",
        help="Output file path",
    )
    parser.add_argument(
        "--seed", type=int, default=42, help="Random seed for reproducibility"
    )

    args = parser.parse_args()

    print(f"🎲 Generating {args.rows:,} rows of synthetic data...")
    print(f"📁 Output: {args.output}")

    # Create output directory
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    # Generate data
    generator = EcommerceDataGenerator(seed=args.seed)
    data = generator.generate_messy_ecommerce_data(args.rows)

    # Save to file
    data.write_csv(args.output)

    print(f"✅ Generated {data.height:,} rows with {data.width} columns")
    print(f"💾 Saved to: {args.output}")
    print(f"📊 File size: {Path(args.output).stat().st_size / (1024*1024):.1f} MB")


if __name__ == "__main__":
    main()

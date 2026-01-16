"""
Synthetic E-commerce Data Generator

Generates realistic but messy e-commerce sales data for testing the data pipeline.
Creates exactly the type of data quality issues described in the assignment.
"""

import random
from datetime import datetime

import numpy as np
import polars as pl
from faker import Faker

fake = Faker()


class EcommerceDataGenerator:
    """Generate synthetic e-commerce data with realistic quality issues."""

    def __init__(self, seed: int = 42):
        """Initialize the generator with a seed for reproducibility."""
        fake.seed_instance(seed)
        random.seed(seed)
        np.random.seed(seed)

        # Product catalogs with variations
        self.products = [
            "iPhone 14",
            "Samsung Galaxy S23",
            "MacBook Pro",
            "Dell XPS 13",
            "AirPods Pro",
            "Sony WH-1000XM5",
            "iPad Air",
            "Microsoft Surface",
            "Nintendo Switch",
            "PlayStation 5",
            "Xbox Series X",
            "Apple Watch",
            "Canon EOS R5",
            "GoPro Hero 11",
            "Kindle Paperwhite",
            "Echo Dot",
        ]

        self.categories = [
            "Electronics",
            "Computers",
            "Mobile",
            "Gaming",
            "Audio",
            "Photography",
            "Books",
            "Smart Home",
        ]

        self.regions = [
            "New York",
            "California",
            "Texas",
            "Florida",
            "Illinois",
            "Pennsylvania",
            "Ohio",
            "Georgia",
            "North Carolina",
            "Michigan",
        ]

    def introduce_data_quality_issues(self, df: pl.DataFrame) -> pl.DataFrame:
        """Add realistic data quality issues to clean data."""

        # Convert to pandas for easier manipulation, then back to polars
        df_pd = df.to_pandas()
        n_rows = len(df_pd)

        # Convert columns to object type to allow mixed data types during quality issues introduction
        df_pd["quantity"] = df_pd["quantity"].astype("object")
        df_pd["sale_date"] = df_pd["sale_date"].astype("object")

        # 1. Order ID variations (10% affected)
        order_id_mask = np.random.random(n_rows) < 0.1
        df_pd.loc[order_id_mask, "order_id"] = df_pd.loc[
            order_id_mask, "order_id"
        ].apply(
            lambda x: random.choice(
                [
                    f"ORD-{x.split('_')[1]}",
                    f"ord{x.split('_')[1]}",
                    x.split("_")[1],  # just numbers
                    x.replace("_", "-").upper(),
                ]
            )
        )

        # 2. Product name variations (15% affected)
        product_mask = np.random.random(n_rows) < 0.15
        df_pd.loc[product_mask, "product_name"] = df_pd.loc[
            product_mask, "product_name"
        ].apply(
            lambda x: random.choice(
                [
                    x.lower(),
                    x.upper(),
                    x.replace(" ", ""),
                    x.replace(" ", "_"),
                    self._add_typos(x),
                ]
            )
        )

        # 3. Category inconsistencies (12% affected)
        category_mask = np.random.random(n_rows) < 0.12
        df_pd.loc[category_mask, "category"] = df_pd.loc[
            category_mask, "category"
        ].apply(
            lambda x: random.choice(
                [
                    x.lower(),
                    x + "s",  # plural
                    self._add_typos(x),
                    x.replace("s", ""),  # remove plural
                ]
            )
        )

        # 4. Quantity issues (8% affected)
        qty_mask = np.random.random(n_rows) < 0.08
        for idx in np.where(qty_mask)[0]:
            current_qty = df_pd.loc[idx, "quantity"]
            df_pd.loc[idx, "quantity"] = random.choice(
                [
                    str(current_qty),  # string numbers
                    (
                        self._number_to_word(current_qty)
                        if current_qty <= 10
                        else str(current_qty)
                    ),
                    str(max(1, abs(int(current_qty)))),  # ensure positive string
                    (
                        "0" if random.random() < 0.2 else str(current_qty)
                    ),  # zero as string
                ]
            )

        # 5. Price and discount issues (5% affected)
        price_mask = np.random.random(n_rows) < 0.05
        df_pd.loc[price_mask, "unit_price"] = df_pd.loc[price_mask, "unit_price"].apply(
            lambda x: random.choice(
                [
                    -x if random.random() < 0.3 else x,
                    x * 1000 if random.random() < 0.2 else x,  # wrong decimal
                    0 if random.random() < 0.1 else x,
                ]
            )
        )

        # 6. Discount percent issues (7% affected)
        discount_mask = np.random.random(n_rows) < 0.07
        df_pd.loc[discount_mask, "discount_percent"] = df_pd.loc[
            discount_mask, "discount_percent"
        ].apply(
            lambda x: random.choice(
                [
                    x * 100 if x < 1 else x,  # percentage vs decimal confusion
                    -x if random.random() < 0.2 else x,
                    x + 100 if random.random() < 0.1 else x,  # over 100%
                ]
            )
        )

        # 7. Region variations (20% affected)
        region_mask = np.random.random(n_rows) < 0.20
        df_pd.loc[region_mask, "region"] = df_pd.loc[region_mask, "region"].apply(
            lambda x: random.choice(
                [
                    x.lower(),
                    x.upper(),
                    x.replace(" ", ""),
                    self._region_abbreviation(x),
                    self._add_typos(x),
                ]
            )
        )

        # 8. Date format variations (10% affected)
        import pandas as pd

        date_mask = np.random.random(n_rows) < 0.10
        df_pd.loc[date_mask, "sale_date"] = df_pd.loc[date_mask, "sale_date"].apply(
            lambda x: (
                random.choice(
                    [
                        x.strftime("%m/%d/%Y"),
                        x.strftime("%d-%m-%Y"),
                        x.strftime("%B %d, %Y"),
                        x.strftime("%Y%m%d"),
                    ]
                )
                if not pd.isna(x)
                else x
            )
        )

        # 9. Add some null values (2% affected)
        null_mask = np.random.random(n_rows) < 0.02
        columns_to_null = ["product_name", "category", "region", "sale_date"]
        for col in columns_to_null:
            col_null_mask = null_mask & (np.random.random(n_rows) < 0.25)
            df_pd.loc[col_null_mask, col] = None

        # 10. Introduce duplicate order_ids (3% affected)
        duplicate_mask = np.random.random(n_rows) < 0.03
        if duplicate_mask.sum() > 0:
            duplicate_ids = (
                df_pd.loc[~duplicate_mask, "order_id"]
                .sample(min(duplicate_mask.sum(), len(df_pd.loc[~duplicate_mask])))
                .values
            )
            df_pd.loc[duplicate_mask, "order_id"] = np.random.choice(
                duplicate_ids, duplicate_mask.sum()
            )

        # Convert mixed-type columns to strings before returning
        df_pd["quantity"] = df_pd["quantity"].astype(str)
        df_pd["sale_date"] = df_pd["sale_date"].astype(str)

        return pl.from_pandas(
            df_pd,
            schema_overrides={
                "order_id": pl.Utf8,
                "product_name": pl.Utf8,
                "category": pl.Utf8,
                "quantity": pl.Utf8,  # Keep as string since we introduced string values
                "unit_price": pl.Float64,
                "discount_percent": pl.Float64,
                "region": pl.Utf8,
                "sale_date": pl.Utf8,  # Keep as string since we introduced date format variations
                "revenue": pl.Float64,
            },
        )

    def _add_typos(self, text: str) -> str:
        """Add realistic typos to text."""
        if len(text) < 3:
            return text

        typos = [
            lambda s: s.replace("e", "") if "e" in s else s,  # missing letters
            lambda s: s.replace("o", "0") if "o" in s else s,  # character substitution
            lambda s: s.replace("i", "1") if "i" in s else s,
            lambda s: (
                s + random.choice("sx") if random.random() < 0.3 else s
            ),  # extra letters
            lambda s: s[:-1] if len(s) > 2 else s,  # truncation
        ]

        return random.choice(typos)(text)

    def _number_to_word(self, num: int) -> str:
        """Convert small numbers to words."""
        words = {
            1: "one",
            2: "two",
            3: "three",
            4: "four",
            5: "five",
            6: "six",
            7: "seven",
            8: "eight",
            9: "nine",
            10: "ten",
        }
        return words.get(num, str(num))

    def _region_abbreviation(self, region: str) -> str:
        """Get common abbreviations for regions."""
        abbrevs = {
            "New York": "NY",
            "California": "CA",
            "Texas": "TX",
            "Florida": "FL",
            "Illinois": "IL",
            "Pennsylvania": "PA",
            "Ohio": "OH",
            "Georgia": "GA",
            "North Carolina": "NC",
            "Michigan": "MI",
        }
        return abbrevs.get(region, region[:2].upper())

    def generate_clean_data(self, n_rows: int, progress_callback=None) -> pl.DataFrame:
        """Generate clean e-commerce data before introducing quality issues.

        Args:
            n_rows: Number of rows to generate
            progress_callback: Optional callback function(current_rows, total_rows) for progress updates
        """

        data = []
        start_date = datetime(2022, 1, 1)
        end_date = datetime(2024, 12, 31)

        if progress_callback:
            progress_callback(0, n_rows, "Starting data generation...")
        else:
            print(f"Generating {n_rows:,} rows of clean data...")

        for i in range(n_rows):
            if i % 100000 == 0 and i > 0:
                if progress_callback:
                    progress_callback(i, n_rows, f"Generated {i:,} rows...")
                else:
                    print(f"Generated {i:,} rows...")

            # Generate base record
            order_id = f"order_{fake.random_int(min=100000, max=999999)}_{i}"
            product = random.choice(self.products)
            category = random.choice(self.categories)
            quantity = fake.random_int(min=1, max=20)
            unit_price = round(fake.random.uniform(10, 2000), 2)
            discount_percent = round(fake.random.uniform(0, 30), 1)
            region = random.choice(self.regions)
            sale_date = fake.date_between(start_date=start_date, end_date=end_date)

            # Calculate revenue
            discounted_price = unit_price * (1 - discount_percent / 100)
            revenue = round(quantity * discounted_price, 2)

            data.append(
                {
                    "order_id": order_id,
                    "product_name": product,
                    "category": category,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount_percent": discount_percent,
                    "region": region,
                    "sale_date": sale_date,
                    "revenue": revenue,
                }
            )

        # Final update when clean data generation is complete
        if progress_callback:
            progress_callback(
                n_rows, n_rows, f"Generated {n_rows:,} rows of clean data"
            )

        return pl.DataFrame(data)

    def generate_messy_ecommerce_data(
        self, n_rows: int = 100000, progress_callback=None
    ) -> pl.DataFrame:
        """Generate messy e-commerce data with quality issues.

        Args:
            n_rows: Number of rows to generate
            progress_callback: Optional callback function(current_rows, total_rows, message) for progress updates
        """

        # Generate clean data first
        clean_df = self.generate_clean_data(n_rows, progress_callback)

        if progress_callback:
            progress_callback(n_rows, n_rows, "Introducing data quality issues...")
        else:
            print("Introducing data quality issues...")

        # Add quality issues
        messy_df = self.introduce_data_quality_issues(clean_df)

        if progress_callback:
            progress_callback(
                n_rows,
                n_rows,
                f"Generated {n_rows:,} rows with realistic data quality issues",
            )
        else:
            print(f"Generated {n_rows:,} rows with realistic data quality issues")
        return messy_df


# Example usage and testing
if __name__ == "__main__":
    generator = EcommerceDataGenerator()

    # Generate small sample for testing
    sample_data = generator.generate_messy_ecommerce_data(1000)
    print("\nSample of generated messy data:")
    print(sample_data.head(10))

    # Save sample to CSV
    sample_data.write_csv("data/raw/sample_messy_data.csv")
    print("\nSample data saved to data/raw/sample_messy_data.csv")

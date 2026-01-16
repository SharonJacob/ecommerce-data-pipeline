"""
Data Cleaning and Quality Enhancement Module

Implements comprehensive cleaning rules for messy e-commerce data.
Handles data type issues, inconsistencies, duplicates, and validation.
"""

import re
from datetime import datetime
from difflib import get_close_matches
from typing import Any, Dict, Optional

import polars as pl


class DataCleaner:
    """Comprehensive data cleaning for e-commerce datasets."""

    def __init__(self):
        """Initialize cleaning rules and lookup tables."""

        # Standard category mappings
        self.category_mappings = {
            "electronic": "Electronics",
            "electronics": "Electronics",
            "electrncs": "Electronics",
            "computer": "Computers",
            "computers": "Computers",
            "computing": "Computers",
            "mobile": "Mobile",
            "phone": "Mobile",
            "phones": "Mobile",
            "gaming": "Gaming",
            "games": "Gaming",
            "audio": "Audio",
            "sound": "Audio",
            "photography": "Photography",
            "camera": "Photography",
            "book": "Books",
            "books": "Books",
            "smart home": "Smart Home",
            "smarthome": "Smart Home",
            "home": "Smart Home",
        }

        # Region standardization
        self.region_mappings = {
            "ny": "New York",
            "n.y.": "New York",
            "new york": "New York",
            "newyork": "New York",
            "ca": "California",
            "california": "California",
            "tx": "Texas",
            "texas": "Texas",
            "fl": "Florida",
            "florida": "Florida",
            "il": "Illinois",
            "illinois": "Illinois",
            "pa": "Pennsylvania",
            "pennsylvania": "Pennsylvania",
            "oh": "Ohio",
            "ohio": "Ohio",
            "ga": "Georgia",
            "georgia": "Georgia",
            "nc": "North Carolina",
            "north carolina": "North Carolina",
            "mi": "Michigan",
            "michigan": "Michigan",
        }

        # Word to number mappings
        self.word_to_number = {
            "zero": 0,
            "one": 1,
            "two": 2,
            "three": 3,
            "four": 4,
            "five": 5,
            "six": 6,
            "seven": 7,
            "eight": 8,
            "nine": 9,
            "ten": 10,
        }

        # Date format patterns
        self.date_patterns = [
            r"^\d{4}-\d{2}-\d{2}$",  # YYYY-MM-DD
            r"^\d{2}/\d{2}/\d{4}$",  # MM/DD/YYYY
            r"^\d{2}-\d{2}-\d{4}$",  # DD-MM-YYYY
            r"^\d{8}$",  # YYYYMMDD
        ]

        # Statistics tracking
        self.cleaning_stats = {}

    def clean_order_ids(self, df: pl.DataFrame) -> pl.DataFrame:
        """Standardize order ID format and handle duplicates."""

        print("Cleaning order IDs...")

        df = df.with_columns(
            [
                # Standardize format: extract numeric part and create uniform format
                pl.col("order_id")
                .str.replace_all(r"[^\d]", "", literal=False)  # Extract numbers only
                .str.to_lowercase()
                .map_elements(
                    lambda x: (
                        f"order_{x}"
                        if x and x.isdigit()
                        else f"order_{hash(str(x)) % 1000000}"
                    )
                )
                .alias("order_id_clean")
            ]
        )

        # Handle duplicates by adding sequence numbers
        df = df.with_row_count("row_num")

        # Create unique order IDs for duplicates
        df = df.with_columns(
            [
                pl.when(pl.col("order_id_clean").is_duplicated())
                .then(pl.col("order_id_clean") + "_" + pl.col("row_num").cast(pl.Utf8))
                .otherwise(pl.col("order_id_clean"))
                .alias("order_id_final")
            ]
        )

        # Replace original column and clean up
        df = df.drop(["order_id", "order_id_clean", "row_num"]).rename(
            {"order_id_final": "order_id"}
        )

        self.cleaning_stats["order_ids"] = {
            "total_processed": df.height,
            "cleaning_rules_applied": ["format_standardization", "duplicate_handling"],
        }

        return df

    def clean_product_names(self, df: pl.DataFrame) -> pl.DataFrame:
        """Standardize product names and fix common issues."""

        print("Cleaning product names...")

        df = df.with_columns(
            [
                pl.col("product_name")
                .str.to_lowercase()
                .str.replace_all(
                    r"[_-]", " ", literal=False
                )  # Replace underscores/hyphens with spaces
                .str.replace_all(r"\s+", " ", literal=False)  # Normalize whitespace
                .str.strip_chars()  # Trim whitespace
                .map_elements(self._fix_product_typos)  # Fix common typos
                .str.to_titlecase()  # Proper case
                .alias("product_name_clean")
            ]
        )

        # Handle nulls
        df = df.with_columns(
            [
                pl.when(
                    pl.col("product_name_clean").is_null()
                    | (pl.col("product_name_clean") == "")
                )
                .then(pl.lit("Unknown Product"))
                .otherwise(pl.col("product_name_clean"))
                .alias("product_name_final")
            ]
        )

        df = df.drop(["product_name", "product_name_clean"]).rename(
            {"product_name_final": "product_name"}
        )

        return df

    def clean_categories(self, df: pl.DataFrame) -> pl.DataFrame:
        """Standardize category names using fuzzy matching."""

        print("Cleaning categories...")

        df = df.with_columns(
            [
                pl.col("category")
                .str.to_lowercase()
                .str.strip_chars()
                .map_elements(self._standardize_category)
                .alias("category_clean")
            ]
        )

        # Handle nulls
        df = df.with_columns(
            [
                pl.when(
                    pl.col("category_clean").is_null()
                    | (pl.col("category_clean") == "")
                )
                .then(pl.lit("Other"))
                .otherwise(pl.col("category_clean"))
                .alias("category_final")
            ]
        )

        df = df.drop(["category", "category_clean"]).rename(
            {"category_final": "category"}
        )

        return df

    def clean_quantities(self, df: pl.DataFrame) -> pl.DataFrame:
        """Convert quantities to proper numeric values."""

        print("Cleaning quantities...")

        df = df.with_columns(
            [
                pl.col("quantity")
                .cast(pl.Utf8)  # Ensure string type first
                .str.to_lowercase()
                .str.strip_chars()
                .map_elements(self._convert_quantity_to_numeric)
                .alias("quantity_clean")
            ]
        )

        # Set invalid quantities to 1 (reasonable default)
        df = df.with_columns(
            [
                pl.when(
                    (pl.col("quantity_clean") <= 0) | pl.col("quantity_clean").is_null()
                )
                .then(pl.lit(1))
                .otherwise(pl.col("quantity_clean"))
                .alias("quantity_final")
            ]
        )

        df = df.drop(["quantity", "quantity_clean"]).rename(
            {"quantity_final": "quantity"}
        )

        return df

    def clean_prices_and_discounts(self, df: pl.DataFrame) -> pl.DataFrame:
        """Clean unit prices and discount percentages."""

        print("Cleaning prices and discounts...")

        # Clean unit prices
        df = df.with_columns(
            [
                pl.when(pl.col("unit_price") <= 0)
                .then(pl.lit(10.0))  # Default reasonable price
                .when(pl.col("unit_price") > 10000)
                .then(pl.col("unit_price") / 100)  # Likely decimal point error
                .otherwise(pl.col("unit_price"))
                .alias("unit_price_clean")
            ]
        )

        # Clean discount percentages
        df = df.with_columns(
            [
                pl.when(pl.col("discount_percent") < 0)
                .then(pl.lit(0.0))
                .when(pl.col("discount_percent") > 100)
                .then(
                    pl.col("discount_percent") / 100
                )  # Convert from percentage to decimal
                .when(pl.col("discount_percent") > 50)
                .then(pl.lit(50.0))  # Cap at 50%
                .otherwise(pl.col("discount_percent"))
                .alias("discount_percent_clean")
            ]
        )

        # Update columns
        df = df.drop(["unit_price", "discount_percent"]).rename(
            {
                "unit_price_clean": "unit_price",
                "discount_percent_clean": "discount_percent",
            }
        )

        return df

    def clean_regions(self, df: pl.DataFrame) -> pl.DataFrame:
        """Standardize region names."""

        print("Cleaning regions...")

        df = df.with_columns(
            [
                pl.col("region")
                .str.to_lowercase()
                .str.strip_chars()
                .str.replace_all(r"[^\w\s]", "", literal=False)  # Remove punctuation
                .map_elements(self._standardize_region)
                .alias("region_clean")
            ]
        )

        # Handle nulls
        df = df.with_columns(
            [
                pl.when(
                    pl.col("region_clean").is_null() | (pl.col("region_clean") == "")
                )
                .then(pl.lit("Unknown"))
                .otherwise(pl.col("region_clean"))
                .alias("region_final")
            ]
        )

        df = df.drop(["region", "region_clean"]).rename({"region_final": "region"})

        return df

    def clean_dates(self, df: pl.DataFrame) -> pl.DataFrame:
        """Parse and standardize sale dates with multiple format support."""

        print("Cleaning sale dates...")

        # Handle dates that are already datetime/date objects
        if df["sale_date"].dtype in [pl.Date, pl.Datetime]:
            return df  # Already properly formatted

        # Convert to string first
        df = df.with_columns([pl.col("sale_date").cast(pl.Utf8).alias("sale_date_str")])

        # Try multiple date formats in order of likelihood
        # Start with null column
        df = df.with_columns([pl.lit(None).cast(pl.Date).alias("sale_date_clean")])

        # List of date formats to try (in order of frequency)
        date_formats = [
            "%Y-%m-%d %H:%M:%S",  # 2022-04-06 00:00:00
            "%Y-%m-%d",  # 2022-04-06
            "%m/%d/%Y",  # 09/02/2022
            "%d-%m-%Y",  # 01-05-2022
            "%m-%d-%Y",  # 10-07-2023
            "%Y%m%d",  # 20220306
            "%B %d, %Y",  # May 19, 2023
            "%b %d, %Y",  # Jan 15, 2023
            "%d %B %Y",  # 19 May 2023
            "%d %b %Y",  # 19 May 2023
        ]

        # Try each format and fill in nulls
        for fmt in date_formats:
            df = df.with_columns(
                [
                    pl.when(pl.col("sale_date_clean").is_null())
                    .then(pl.col("sale_date_str").str.to_date(format=fmt, strict=False))
                    .otherwise(pl.col("sale_date_clean"))
                    .alias("sale_date_clean")
                ]
            )

        # For any remaining nulls, try a more flexible approach
        # Extract date parts from common patterns
        df = df.with_columns(
            [
                pl.when(pl.col("sale_date_clean").is_null())
                .then(
                    # Try to extract YYYY-MM-DD pattern from any string
                    pl.col("sale_date_str")
                    .str.extract(r"(\d{4}-\d{2}-\d{2})", 1)
                    .str.to_date(format="%Y-%m-%d", strict=False)
                )
                .otherwise(pl.col("sale_date_clean"))
                .alias("sale_date_clean")
            ]
        )

        # Handle remaining nulls - try to extract year from string and create Jan 1 date
        # This is a fallback for dates that don't match any format
        df = df.with_columns(
            [
                pl.when(
                    (pl.col("sale_date_clean").is_null())
                    & (
                        pl.col("sale_date_str")
                        .str.extract(r"(\d{4})", 1)
                        .cast(pl.Int64, strict=False)
                        >= 2000
                    )
                    & (
                        pl.col("sale_date_str")
                        .str.extract(r"(\d{4})", 1)
                        .cast(pl.Int64, strict=False)
                        <= 2100
                    )
                )
                .then(
                    pl.date(
                        pl.col("sale_date_str")
                        .str.extract(r"(\d{4})", 1)
                        .cast(pl.Int64, strict=False),
                        1,
                        1,
                    )
                )
                .otherwise(pl.col("sale_date_clean"))
                .alias("sale_date_clean")
            ]
        )

        # Final fallback: only use default date if absolutely no date info could be extracted
        # Count how many we successfully parsed
        parsed_count = df.filter(pl.col("sale_date_clean").is_not_null()).height
        total_count = df.height

        if parsed_count < total_count:
            print(
                f"Warning: {total_count - parsed_count} dates could not be parsed, using fallback date"
            )
            df = df.with_columns(
                [
                    pl.when(pl.col("sale_date_clean").is_null())
                    .then(
                        pl.date(2023, 1, 1)
                    )  # Fallback only for truly unparseable dates
                    .otherwise(pl.col("sale_date_clean"))
                    .alias("sale_date_final")
                ]
            )
        else:
            df = df.with_columns([pl.col("sale_date_clean").alias("sale_date_final")])

        df = df.drop(["sale_date", "sale_date_str", "sale_date_clean"]).rename(
            {"sale_date_final": "sale_date"}
        )

        return df

    def recalculate_revenue(self, df: pl.DataFrame) -> pl.DataFrame:
        """Recalculate revenue based on cleaned data."""

        print("Recalculating revenue...")

        df = df.with_columns(
            [
                (
                    pl.col("quantity")
                    * pl.col("unit_price")
                    * (1 - pl.col("discount_percent") / 100)
                )
                .round(2)
                .alias("revenue")
            ]
        )

        return df

    def clean_all(self, df: pl.DataFrame) -> pl.DataFrame:
        """Apply all cleaning rules in sequence."""

        print(f"Starting comprehensive data cleaning for {df.height:,} rows...")
        start_time = datetime.now()

        # Apply cleaning rules in order
        df = self.clean_order_ids(df)
        df = self.clean_product_names(df)
        df = self.clean_categories(df)
        df = self.clean_quantities(df)
        df = self.clean_prices_and_discounts(df)
        df = self.clean_regions(df)
        df = self.clean_dates(df)
        df = self.recalculate_revenue(df)

        cleaning_time = (datetime.now() - start_time).total_seconds()

        print(f"Data cleaning completed in {cleaning_time:.1f} seconds")
        print(f"Cleaned {df.height:,} rows")

        # Generate cleaning summary
        self.cleaning_stats["overall"] = {
            "total_rows": df.height,
            "cleaning_time_seconds": cleaning_time,
            "rate_rows_per_second": (
                df.height / cleaning_time if cleaning_time > 0 else 0
            ),
        }

        return df

    # Helper methods

    def _fix_product_typos(self, product_name: str) -> str:
        """Fix common product name typos."""
        if not isinstance(product_name, str):
            return str(product_name) if product_name is not None else ""

        # Common fixes
        fixes = {
            "iphone": "iPhone",
            "ipad": "iPad",
            "macbook": "MacBook",
            "airpods": "AirPods",
            "playstation": "PlayStation",
            "xbox": "Xbox",
            "nintendo": "Nintendo",
        }

        lower_name = product_name.lower()
        for typo, correct in fixes.items():
            if typo in lower_name:
                product_name = re.sub(
                    re.escape(typo), correct, product_name, flags=re.IGNORECASE
                )

        return product_name

    def _standardize_category(self, category: str) -> str:
        """Standardize category using lookup table and fuzzy matching."""
        if not isinstance(category, str) or not category:
            return "Other"

        category_lower = category.lower().strip()

        # Direct mapping
        if category_lower in self.category_mappings:
            return self.category_mappings[category_lower]

        # Fuzzy matching
        valid_categories = list(self.category_mappings.values())
        matches = get_close_matches(category.title(), valid_categories, n=1, cutoff=0.7)

        return matches[0] if matches else "Other"

    def _convert_quantity_to_numeric(self, quantity_str: str) -> int:
        """Convert quantity string to numeric value."""
        if not isinstance(quantity_str, str):
            quantity_str = str(quantity_str) if quantity_str is not None else "0"

        quantity_str = quantity_str.lower().strip()

        # Handle word numbers
        if quantity_str in self.word_to_number:
            return self.word_to_number[quantity_str]

        # Extract numeric part
        numeric_match = re.search(r"\d+", quantity_str)
        if numeric_match:
            return max(1, int(numeric_match.group()))

        return 1  # Default

    def _standardize_region(self, region: str) -> str:
        """Standardize region using lookup table."""
        if not isinstance(region, str) or not region:
            return "Unknown"

        region_lower = region.lower().strip()

        # Direct mapping
        if region_lower in self.region_mappings:
            return self.region_mappings[region_lower]

        # Fuzzy matching
        valid_regions = list(set(self.region_mappings.values()))
        matches = get_close_matches(region.title(), valid_regions, n=1, cutoff=0.8)

        return matches[0] if matches else region.title()

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string with multiple format support."""
        if not isinstance(date_str, str) or not date_str:
            return None

        date_str = date_str.strip()

        # Try different parsing formats
        formats = [
            "%Y-%m-%d",  # YYYY-MM-DD
            "%m/%d/%Y",  # MM/DD/YYYY
            "%d-%m-%Y",  # DD-MM-YYYY
            "%Y%m%d",  # YYYYMMDD
            "%B %d, %Y",  # Month DD, YYYY
            "%b %d, %Y",  # Mon DD, YYYY
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue

        return None

    def get_cleaning_stats(self) -> Dict[str, Any]:
        """Return cleaning statistics."""
        return self.cleaning_stats


# Example usage and testing
if __name__ == "__main__":
    # Test with sample data
    cleaner = DataCleaner()

    # Create test data with quality issues
    test_data = pl.DataFrame(
        {
            "order_id": [
                "ORD-123",
                "ord456",
                "789",
                "ORD-123",
            ],  # duplicates, format issues
            "product_name": ["iphone 14", "MACBOOK_PRO", "airpods pro", None],
            "category": ["electronic", "computer", "Electrncs", "audio"],
            "quantity": ["5", "two", "-1", "0"],
            "unit_price": [999.99, -50.0, 150000.0, 29.99],  # negative, decimal error
            "discount_percent": [10.5, -5.0, 150.0, 25.0],  # negative, over 100%
            "region": ["ny", "CALIFORNIA", "texas", "new york"],
            "sale_date": ["2023-01-15", "01/20/2023", "2023-12-25", None],
            "revenue": [899.91, 0.0, 0.0, 22.49],  # Will be recalculated
        }
    )

    print("Before cleaning:")
    print(test_data)

    cleaned_data = cleaner.clean_all(test_data)

    print("\nAfter cleaning:")
    print(cleaned_data)

    print("\nCleaning statistics:")
    print(cleaner.get_cleaning_stats())

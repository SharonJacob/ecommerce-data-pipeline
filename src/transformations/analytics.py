"""
Data Transformations Module

Generates analytical datasets using DuckDB for high-performance aggregations:
1. monthly_sales_summary - Revenue, quantity, avg discount by month
2. top_products - Top 10 products by revenue and units
3. anomaly_records - Top 5 highest-revenue records
"""

from datetime import datetime
from typing import Any, Dict, Optional

import duckdb
import polars as pl


class DataTransformer:
    """High-performance analytics using DuckDB integration."""

    def __init__(self):
        """Initialize the transformer with DuckDB connection."""
        self.conn = duckdb.connect()
        self.transformation_stats = {}

    def register_dataframe(self, df: pl.DataFrame, table_name: str = "sales_data"):
        """Register Polars DataFrame with DuckDB for SQL operations."""

        # Convert Polars to Arrow for efficient DuckDB integration
        arrow_table = df.to_arrow()
        self.conn.register(table_name, arrow_table)

        print(f"Registered {df.height:,} rows as table '{table_name}' in DuckDB")

    def generate_monthly_sales_summary(
        self, df: Optional[pl.DataFrame] = None, table_name: str = "sales_data"
    ) -> pl.DataFrame:
        """Generate monthly sales summary.

        Includes revenue, quantity, and discount metrics.
        """

        print("Generating monthly sales summary...")

        if df is not None:
            self.register_dataframe(df, table_name)

        # SQL query for monthly aggregation
        query = f"""
        SELECT
            EXTRACT(YEAR FROM sale_date) AS year,
            EXTRACT(MONTH FROM sale_date) AS month,
            DATE_TRUNC('month', sale_date) AS month_year,
            COUNT(*) AS total_orders,
            COUNT(DISTINCT order_id) AS unique_orders,
            SUM(revenue) AS total_revenue,
            SUM(quantity) AS total_quantity,
            AVG(revenue) AS avg_order_value,
            AVG(discount_percent) AS avg_discount_percent,
            AVG(unit_price) AS avg_unit_price,
            MIN(revenue) AS min_revenue,
            MAX(revenue) AS max_revenue,
            STDDEV(revenue) AS revenue_stddev
        FROM {table_name}
        WHERE sale_date IS NOT NULL
        GROUP BY year, month, month_year
        ORDER BY year, month
        """

        # Execute query and return as Polars DataFrame
        result = self.conn.execute(query).pl()

        # Add month name for readability
        result = result.with_columns(
            [
                pl.col("month")
                .map_elements(self._month_number_to_name)
                .alias("month_name")
            ]
        )

        # Reorder columns
        result = result.select(
            [
                "year",
                "month",
                "month_name",
                "month_year",
                "total_orders",
                "unique_orders",
                "total_revenue",
                "total_quantity",
                "avg_order_value",
                "avg_discount_percent",
                "avg_unit_price",
                "min_revenue",
                "max_revenue",
                "revenue_stddev",
            ]
        )

        self.transformation_stats["monthly_summary"] = {
            "total_months": result.height,
            "date_range": (
                f"{result['year'].min()}-{result['month'].min()} to "
                f"{result['year'].max()}-{result['month'].max()}"
            ),
            "total_revenue": result["total_revenue"].sum(),
            "total_orders": result["total_orders"].sum(),
        }

        print(f"Generated monthly summary for {result.height} months")
        return result

    def generate_top_products(
        self,
        df: Optional[pl.DataFrame] = None,
        table_name: str = "sales_data",
        top_n: int = 10,
    ) -> Dict[str, pl.DataFrame]:
        """Generate top products by revenue and units sold."""

        print(f"Generating top {top_n} products analysis...")

        if df is not None:
            self.register_dataframe(df, table_name)

        # Top products by revenue
        revenue_query = f"""
        SELECT
            product_name,
            category,
            COUNT(*) AS total_orders,
            SUM(quantity) AS total_units_sold,
            SUM(revenue) AS total_revenue,
            AVG(revenue) AS avg_order_revenue,
            AVG(unit_price) AS avg_unit_price,
            AVG(discount_percent) AS avg_discount_percent,
            MAX(revenue) AS max_single_order,
            MIN(sale_date) AS first_sale_date,
            MAX(sale_date) AS last_sale_date
        FROM {table_name}
        GROUP BY product_name, category
        ORDER BY total_revenue DESC
        LIMIT {top_n}
        """

        # Top products by units sold
        units_query = f"""
        SELECT
            product_name,
            category,
            COUNT(*) AS total_orders,
            SUM(quantity) AS total_units_sold,
            SUM(revenue) AS total_revenue,
            AVG(revenue) AS avg_order_revenue,
            AVG(unit_price) AS avg_unit_price,
            AVG(discount_percent) AS avg_discount_percent,
            MAX(quantity) AS max_single_order_quantity,
            MIN(sale_date) AS first_sale_date,
            MAX(sale_date) AS last_sale_date
        FROM {table_name}
        GROUP BY product_name, category
        ORDER BY total_units_sold DESC
        LIMIT {top_n}
        """

        top_by_revenue = self.conn.execute(revenue_query).pl()
        top_by_units = self.conn.execute(units_query).pl()

        # Add ranking columns
        top_by_revenue = top_by_revenue.with_row_count("revenue_rank", offset=1)
        top_by_units = top_by_units.with_row_count("units_rank", offset=1)

        result = {"top_by_revenue": top_by_revenue, "top_by_units": top_by_units}

        self.transformation_stats["top_products"] = {
            "top_n": top_n,
            "highest_revenue_product": (
                top_by_revenue["product_name"][0] if top_by_revenue.height > 0 else None
            ),
            "highest_units_product": (
                top_by_units["product_name"][0] if top_by_units.height > 0 else None
            ),
            "max_product_revenue": (
                top_by_revenue["total_revenue"].max()
                if top_by_revenue.height > 0
                else 0
            ),
            "max_product_units": (
                top_by_units["total_units_sold"].max() if top_by_units.height > 0 else 0
            ),
        }

        print("Generated top products analysis")
        return result

    def generate_anomaly_records(
        self,
        df: Optional[pl.DataFrame] = None,
        table_name: str = "sales_data",
        top_n: int = 5,
    ) -> pl.DataFrame:
        """Identify anomalous high-revenue transactions."""

        print(f"Identifying top {top_n} anomalous high-revenue records...")

        if df is not None:
            self.register_dataframe(df, table_name)

        # Calculate revenue statistics for anomaly detection
        stats_query = f"""
        SELECT
            AVG(revenue) AS mean_revenue,
            STDDEV(revenue) AS stddev_revenue,
            PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY revenue) AS p95_revenue,
            PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY revenue) AS p99_revenue,
            MAX(revenue) AS max_revenue
        FROM {table_name}
        """

        stats = self.conn.execute(stats_query).pl().row(0)
        mean_revenue = stats[0] or 0
        stddev_revenue = stats[1] or 0
        p99_revenue = stats[3] or 0
        max_revenue = stats[4] or 0

        # Define anomaly threshold (3 standard deviations or 99th percentile)
        # Use fallback values if stddev is None/null
        if stddev_revenue is None or stddev_revenue == 0:
            anomaly_threshold = p99_revenue if p99_revenue > 0 else max_revenue * 0.9
        else:
            anomaly_threshold = max(mean_revenue + 3 * stddev_revenue, p99_revenue)

        print(
            f"Anomaly threshold: ${anomaly_threshold:,.2f} "
            f"(mean: ${mean_revenue:,.2f}, stddev: ${stddev_revenue:,.2f}, "
            f"p99: ${p99_revenue:,.2f})"
        )

        # Find anomalous records
        # Use safe division to avoid divide-by-zero errors
        safe_stddev = stddev_revenue if stddev_revenue > 0 else 1
        safe_mean = mean_revenue if mean_revenue > 0 else 1

        anomaly_query = f"""
        SELECT
            order_id,
            product_name,
            category,
            quantity,
            unit_price,
            discount_percent,
            revenue,
            region,
            sale_date,
            -- Calculate deviation from mean (safe division)
            (revenue - {mean_revenue}) / {safe_stddev} AS z_score,
            revenue / {safe_mean} AS revenue_ratio,
            -- Rank by revenue
            ROW_NUMBER() OVER (ORDER BY revenue DESC) AS revenue_rank,
            -- Calculate percentile
            PERCENT_RANK() OVER (ORDER BY revenue) AS revenue_percentile
        FROM {table_name}
        WHERE revenue >= {anomaly_threshold}
        ORDER BY revenue DESC
        LIMIT {top_n}
        """

        anomalies = self.conn.execute(anomaly_query).pl()

        # Add anomaly reason
        anomalies = anomalies.with_columns(
            [
                pl.when(pl.col("quantity") > 50)
                .then(pl.lit("High Quantity"))
                .when(pl.col("unit_price") > 5000)
                .then(pl.lit("High Unit Price"))
                .when(pl.col("discount_percent") < 5)
                .then(pl.lit("Low Discount"))
                .otherwise(pl.lit("Multiple Factors"))
                .alias("anomaly_reason")
            ]
        )

        self.transformation_stats["anomalies"] = {
            "anomaly_threshold": anomaly_threshold,
            "total_anomalies_found": anomalies.height,
            "highest_revenue": (
                anomalies["revenue"].max() if anomalies.height > 0 else 0
            ),
            "mean_revenue": mean_revenue,
            "p99_revenue": p99_revenue,
        }

        print(f"Found {anomalies.height} anomalous records")
        return anomalies

    def generate_category_analysis(
        self, df: Optional[pl.DataFrame] = None, table_name: str = "sales_data"
    ) -> pl.DataFrame:
        """Generate category-level performance analysis."""

        print("Generating category analysis...")

        if df is not None:
            self.register_dataframe(df, table_name)

        query = f"""
        SELECT
            category,
            COUNT(*) AS total_orders,
            COUNT(DISTINCT product_name) AS unique_products,
            SUM(quantity) AS total_units,
            SUM(revenue) AS total_revenue,
            AVG(revenue) AS avg_order_value,
            AVG(unit_price) AS avg_unit_price,
            AVG(discount_percent) AS avg_discount,
            MAX(revenue) AS max_order_value,
            MIN(revenue) AS min_order_value,
            -- Market share calculations
            SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER() AS revenue_share_percent,
            SUM(quantity) * 100.0 / SUM(SUM(quantity)) OVER() AS units_share_percent
        FROM {table_name}
        GROUP BY category
        ORDER BY total_revenue DESC
        """

        result = self.conn.execute(query).pl()

        # Add performance ranking
        result = result.with_columns(
            [
                pl.col("total_revenue")
                .rank(method="ordinal", descending=True)
                .alias("revenue_rank"),
                pl.col("total_units")
                .rank(method="ordinal", descending=True)
                .alias("units_rank"),
                pl.col("avg_order_value")
                .rank(method="ordinal", descending=True)
                .alias("aov_rank"),
            ]
        )

        print(f"Generated analysis for {result.height} categories")
        return result

    def generate_regional_analysis(
        self, df: Optional[pl.DataFrame] = None, table_name: str = "sales_data"
    ) -> pl.DataFrame:
        """Generate regional performance analysis."""

        print("Generating regional analysis...")

        if df is not None:
            self.register_dataframe(df, table_name)

        query = f"""
        SELECT
            region,
            COUNT(*) AS total_orders,
            COUNT(DISTINCT product_name) AS unique_products,
            COUNT(DISTINCT category) AS unique_categories,
            SUM(quantity) AS total_units,
            SUM(revenue) AS total_revenue,
            AVG(revenue) AS avg_order_value,
            AVG(discount_percent) AS avg_discount,
            -- Regional market share
            SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER() AS revenue_share_percent,
            -- Revenue per order
            SUM(revenue) / COUNT(*) AS revenue_per_order,
            -- Units per order
            SUM(quantity) / COUNT(*) AS units_per_order
        FROM {table_name}
        GROUP BY region
        ORDER BY total_revenue DESC
        """

        result = self.conn.execute(query).pl()

        # Add performance rankings
        result = result.with_columns(
            [
                pl.col("total_revenue")
                .rank(method="ordinal", descending=True)
                .alias("revenue_rank"),
                pl.col("avg_order_value")
                .rank(method="ordinal", descending=True)
                .alias("aov_rank"),
                pl.col("total_orders")
                .rank(method="ordinal", descending=True)
                .alias("orders_rank"),
            ]
        )

        print(f"Generated analysis for {result.height} regions")
        return result

    def generate_all_analytics(self, df: pl.DataFrame) -> Dict[str, Any]:
        """Generate all analytical datasets."""

        print(f"Generating comprehensive analytics for {df.height:,} rows...")
        start_time = datetime.now()

        # Register the main dataset
        self.register_dataframe(df, "sales_data")

        # Generate all analytics
        results = {
            "monthly_sales_summary": self.generate_monthly_sales_summary(),
            "top_products": self.generate_top_products(),
            "anomaly_records": self.generate_anomaly_records(),
            "category_analysis": self.generate_category_analysis(),
            "regional_analysis": self.generate_regional_analysis(),
        }

        processing_time = (datetime.now() - start_time).total_seconds()

        # Overall statistics
        self.transformation_stats["overall"] = {
            "total_input_rows": df.height,
            "processing_time_seconds": processing_time,
            "analytics_generated": len(results),
            "rate_rows_per_second": (
                df.height / processing_time if processing_time > 0 else 0
            ),
        }

        print(f"Analytics generation completed in {processing_time:.1f} seconds")
        return results

    def save_analytics_to_files(
        self, analytics: Dict[str, Any], output_dir: str = "data/output"
    ):
        """Save all analytics to CSV and Parquet files."""

        print(f"Saving analytics to {output_dir}...")

        # Create output directory
        import os

        os.makedirs(output_dir, exist_ok=True)

        # Save each analytic dataset
        for name, data in analytics.items():
            if isinstance(data, dict):  # Handle nested dictionaries (like top_products)
                for sub_name, sub_data in data.items():
                    filename = f"{name}_{sub_name}"
                    sub_data.write_csv(f"{output_dir}/{filename}.csv")
                    sub_data.write_parquet(f"{output_dir}/{filename}.parquet")
                    print(f"Saved {filename}: {sub_data.height} rows")
            else:
                data.write_csv(f"{output_dir}/{name}.csv")
                data.write_parquet(f"{output_dir}/{name}.parquet")
                print(f"Saved {name}: {data.height} rows")

        # Save transformation statistics
        import json

        with open(f"{output_dir}/transformation_stats.json", "w") as f:
            # Convert any non-serializable objects to strings
            stats_copy = {}
            for k, v in self.transformation_stats.items():
                if isinstance(v, dict):
                    stats_copy[k] = {str(k2): str(v2) for k2, v2 in v.items()}
                else:
                    stats_copy[k] = str(v)
            json.dump(stats_copy, f, indent=2)

        print(f"Analytics saved to {output_dir}/")

    def get_transformation_stats(self) -> Dict[str, Any]:
        """Get transformation statistics."""
        return self.transformation_stats

    def _month_number_to_name(self, month_num: int) -> str:
        """Convert month number to name."""
        months = [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ]
        return months[month_num - 1] if 1 <= month_num <= 12 else f"Month_{month_num}"

    def close_connection(self):
        """Close DuckDB connection."""
        if self.conn:
            self.conn.close()


# Example usage and testing
if __name__ == "__main__":
    # Test the transformer with sample data
    transformer = DataTransformer()

    # Create test data
    from datetime import date

    test_data = pl.DataFrame(
        {
            "order_id": [f"order_{i}" for i in range(100)],
            "product_name": ["iPhone 14"] * 30
            + ["MacBook Pro"] * 25
            + ["AirPods Pro"] * 25
            + ["iPad Air"] * 20,
            "category": ["Mobile"] * 55 + ["Computers"] * 25 + ["Audio"] * 20,
            "quantity": [1, 2, 1, 3] * 25,
            "unit_price": [999.99, 2499.99, 249.99, 599.99] * 25,
            "discount_percent": [10.0, 15.0, 5.0, 20.0] * 25,
            "revenue": [899.91, 2124.99, 237.49, 479.99] * 25,
            "region": ["New York", "California", "Texas", "Florida"] * 25,
            "sale_date": [date(2023, i % 12 + 1, (i % 28) + 1) for i in range(100)],
        }
    )

    print("Generating analytics for test data...")
    analytics = transformer.generate_all_analytics(test_data)

    print("\nMonthly Sales Summary:")
    print(analytics["monthly_sales_summary"].head())

    print("\nTop Products by Revenue:")
    print(analytics["top_products"]["top_by_revenue"].head())

    print("\nAnomalous Records:")
    print(analytics["anomaly_records"])

    print("\nTransformation Statistics:")
    print(transformer.get_transformation_stats())

    transformer.close_connection()

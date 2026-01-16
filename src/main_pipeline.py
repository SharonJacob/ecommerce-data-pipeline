"""
Main Pipeline Orchestrator

Coordinates the entire data engineering pipeline:
1. Data generation (if needed)
2. Data ingestion and loading
3. Data cleaning and quality enhancement
4. Analytical transformations
5. Results export

Designed for scalable processing of 100M+ row datasets.
"""

import argparse
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

import polars as pl

# Add src to path for imports
sys.path.append(str(Path(__file__).parent))

try:
    from cleaning.data_cleaner import DataCleaner
    from data_generation.synthetic_data import EcommerceDataGenerator
    from ingestion.data_loader import DataIngestionPipeline
    from transformations.analytics import DataTransformer
    from utils.config import PipelineConfig
    from utils.logger import setup_logger
except ImportError as e:
    print(f"Import error: {e}")
    # Try alternative imports for when running from project root
    sys.path.append(str(Path(__file__).parent.parent))
    from src.cleaning.data_cleaner import DataCleaner
    from src.data_generation.synthetic_data import EcommerceDataGenerator
    from src.ingestion.data_loader import DataIngestionPipeline
    from src.transformations.analytics import DataTransformer
    from src.utils.config import PipelineConfig
    from src.utils.logger import setup_logger


class EcommercePipeline:
    """Main pipeline orchestrator for e-commerce data processing."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the pipeline with configuration."""

        self.config = PipelineConfig(config or {})
        self.logger = setup_logger("ecommerce_pipeline", self.config.log_level)

        # Initialize components
        self.data_generator = EcommerceDataGenerator(seed=self.config.random_seed)
        self.ingestion = DataIngestionPipeline(chunk_size=self.config.chunk_size)
        self.cleaner = DataCleaner()
        self.transformer = DataTransformer()

        # Pipeline statistics
        self.pipeline_stats = {}

        self.logger.info(
            f"Pipeline initialized with chunk size: {self.config.chunk_size:,}"
        )

    def run_full_pipeline(
        self,
        input_file: Optional[str] = None,
        n_rows: int = 100000,
        generate_data: bool = True,
        output_dir: str = "data/output",
    ) -> Dict[str, Any]:
        """Run the complete data engineering pipeline.

        Args:
            input_file: Path to input CSV file (optional)
            n_rows: Number of rows to generate if creating synthetic data
            generate_data: Whether to generate synthetic data
            output_dir: Directory for output files

        Returns:
            Dictionary with pipeline results and statistics
        """

        self.logger.info("=" * 80)
        self.logger.info("STARTING E-COMMERCE DATA ENGINEERING PIPELINE")
        self.logger.info("=" * 80)

        start_time = time.time()

        try:
            # Step 1: Data Generation or Loading
            if generate_data or not input_file:
                raw_data = self._step_1_generate_data(n_rows)
            else:
                raw_data = self._step_1_load_data(input_file)

            # Step 2: Data Cleaning
            cleaned_data = self._step_2_clean_data(raw_data)

            # Step 3: Data Transformation & Analytics
            analytics = self._step_3_transform_data(cleaned_data)

            # Step 4: Export Results
            self._step_4_export_results(analytics, cleaned_data, output_dir)

            # Step 5: Generate Summary
            pipeline_time = time.time() - start_time
            summary = self._generate_pipeline_summary(pipeline_time)

            self.logger.info("=" * 80)
            self.logger.info("PIPELINE COMPLETED SUCCESSFULLY!")
            self.logger.info("=" * 80)

            return summary

        except Exception as e:
            self.logger.error(f"Pipeline failed: {str(e)}")
            raise
        finally:
            # Clean up
            self.transformer.close_connection()

    def _step_1_generate_data(self, n_rows: int) -> pl.DataFrame:
        """Step 1: Generate synthetic messy data."""

        self.logger.info(f"STEP 1: Generating {n_rows:,} rows of synthetic data")
        self.logger.info("-" * 50)

        start_time = time.time()

        # Generate data
        raw_data = self.data_generator.generate_messy_ecommerce_data(n_rows)

        # Save raw data
        raw_file = "data/raw/generated_messy_data.csv"
        os.makedirs(os.path.dirname(raw_file), exist_ok=True)
        raw_data.write_csv(raw_file)

        generation_time = time.time() - start_time

        self.pipeline_stats["data_generation"] = {
            "rows_generated": raw_data.height,
            "columns": raw_data.width,
            "generation_time_seconds": generation_time,
            "rate_rows_per_second": raw_data.height / generation_time,
            "output_file": raw_file,
        }

        self.logger.info(
            f"Generated {raw_data.height:,} rows in {generation_time:.1f}s"
        )
        self.logger.info(f"Data saved to: {raw_file}")

        return raw_data

    def _step_1_load_data(self, input_file: str) -> pl.DataFrame:
        """Step 1: Load data from existing file."""

        self.logger.info(f"STEP 1: Loading data from {input_file}")
        self.logger.info("-" * 50)

        start_time = time.time()

        # Check if file exists
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")

        # Load data efficiently based on file type
        if input_file.endswith(".parquet"):
            # Load Parquet directly
            raw_data = pl.read_parquet(input_file)
        else:
            # Process CSV in chunks and combine
            chunks = []
            for chunk in self.ingestion.read_csv_chunked(input_file):
                chunks.append(chunk)
            raw_data = pl.concat(chunks) if chunks else pl.DataFrame()

        loading_time = time.time() - start_time

        self.pipeline_stats["data_loading"] = {
            "input_file": input_file,
            "rows_loaded": raw_data.height,
            "columns": raw_data.width,
            "loading_time_seconds": loading_time,
            "rate_rows_per_second": (
                raw_data.height / loading_time if loading_time > 0 else 0
            ),
        }

        self.logger.info(f"Loaded {raw_data.height:,} rows in {loading_time:.1f}s")

        return raw_data

    def _step_2_clean_data(self, raw_data: pl.DataFrame) -> pl.DataFrame:
        """Step 2: Clean and enhance data quality."""

        self.logger.info(f"STEP 2: Cleaning {raw_data.height:,} rows of data")
        self.logger.info("-" * 50)

        start_time = time.time()

        # Perform data cleaning
        cleaned_data = self.cleaner.clean_all(raw_data)

        # Save cleaned data
        cleaned_file = "data/processed/cleaned_data.parquet"
        os.makedirs(os.path.dirname(cleaned_file), exist_ok=True)
        cleaned_data.write_parquet(cleaned_file, compression="snappy")

        cleaning_time = time.time() - start_time

        self.pipeline_stats["data_cleaning"] = {
            "input_rows": raw_data.height,
            "output_rows": cleaned_data.height,
            "cleaning_time_seconds": cleaning_time,
            "rate_rows_per_second": (
                cleaned_data.height / cleaning_time if cleaning_time > 0 else 0
            ),
            "output_file": cleaned_file,
            "cleaning_stats": self.cleaner.get_cleaning_stats(),
        }

        self.logger.info(
            f"Cleaned {cleaned_data.height:,} rows in {cleaning_time:.1f}s"
        )
        self.logger.info(f"Cleaned data saved to: {cleaned_file}")

        return cleaned_data

    def _step_3_transform_data(self, cleaned_data: pl.DataFrame) -> Dict[str, Any]:
        """Step 3: Generate analytical transformations."""

        self.logger.info(
            f"STEP 3: Generating analytics for {cleaned_data.height:,} rows"
        )
        self.logger.info("-" * 50)

        start_time = time.time()

        # Generate all analytics
        analytics = self.transformer.generate_all_analytics(cleaned_data)

        transformation_time = time.time() - start_time

        self.pipeline_stats["transformations"] = {
            "input_rows": cleaned_data.height,
            "analytics_generated": len(analytics),
            "transformation_time_seconds": transformation_time,
            "rate_rows_per_second": (
                cleaned_data.height / transformation_time
                if transformation_time > 0
                else 0
            ),
            "transformation_stats": self.transformer.get_transformation_stats(),
        }

        self.logger.info(
            f"Generated {len(analytics)} analytical datasets in {transformation_time:.1f}s"
        )

        return analytics

    def _step_4_export_results(
        self, analytics: Dict[str, Any], cleaned_data: pl.DataFrame, output_dir: str
    ):
        """Step 4: Export all results to files."""

        self.logger.info(f"STEP 4: Exporting results to {output_dir}")
        self.logger.info("-" * 50)

        start_time = time.time()

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Save analytics
        self.transformer.save_analytics_to_files(analytics, output_dir)

        # Save final cleaned dataset sample (first 10k rows for inspection)
        sample_size = min(10000, cleaned_data.height)
        sample_data = cleaned_data.head(sample_size)
        sample_data.write_csv(f"{output_dir}/cleaned_data_sample.csv")

        export_time = time.time() - start_time

        self.pipeline_stats["export"] = {
            "output_directory": output_dir,
            "files_exported": len(analytics) * 2 + 1,  # CSV + Parquet for each + sample
            "export_time_seconds": export_time,
            "sample_rows_exported": sample_size,
        }

        self.logger.info(f"Results exported to {output_dir} in {export_time:.1f}s")

    def _generate_pipeline_summary(self, total_time: float) -> Dict[str, Any]:
        """Generate comprehensive pipeline summary."""

        # Aggregate statistics
        summary = {
            "pipeline_execution": {
                "total_time_seconds": total_time,
                "total_time_minutes": total_time / 60,
                "success": True,
            },
            "data_volumes": {
                "input_rows": self.pipeline_stats.get("data_generation", {}).get(
                    "rows_generated"
                )
                or self.pipeline_stats.get("data_loading", {}).get("rows_loaded", 0),
                "output_rows": self.pipeline_stats.get("data_cleaning", {}).get(
                    "output_rows", 0
                ),
                "analytics_datasets": self.pipeline_stats.get(
                    "transformations", {}
                ).get("analytics_generated", 0),
            },
            "performance": {
                "overall_rate_rows_per_second": (
                    self.pipeline_stats.get("data_cleaning", {}).get("output_rows", 0)
                    / total_time
                    if total_time > 0
                    else 0
                ),
                "generation_rate": self.pipeline_stats.get("data_generation", {}).get(
                    "rate_rows_per_second", 0
                ),
                "cleaning_rate": self.pipeline_stats.get("data_cleaning", {}).get(
                    "rate_rows_per_second", 0
                ),
                "transformation_rate": self.pipeline_stats.get(
                    "transformations", {}
                ).get("rate_rows_per_second", 0),
            },
            "detailed_stats": self.pipeline_stats,
        }

        # Log summary
        self.logger.info("PIPELINE SUMMARY:")
        self.logger.info(
            f"  Total execution time: {total_time:.1f} seconds ({total_time/60:.1f} minutes)"
        )
        self.logger.info(f"  Rows processed: {summary['data_volumes']['input_rows']:,}")
        self.logger.info(
            f"  Analytics generated: {summary['data_volumes']['analytics_datasets']}"
        )
        self.logger.info(
            f"  Overall rate: {summary['performance']['overall_rate_rows_per_second']:,.0f} rows/second"
        )

        return summary


def main():
    """Main entry point for the pipeline."""

    parser = argparse.ArgumentParser(description="E-commerce Data Engineering Pipeline")
    parser.add_argument("--input", type=str, help="Input CSV/Parquet file path")
    parser.add_argument(
        "--rows",
        type=int,
        default=100000,
        help="Number of rows to generate (if generating data)",
    )
    parser.add_argument(
        "--generate", action="store_true", help="Generate synthetic data"
    )
    parser.add_argument(
        "--output", type=str, default="data/output", help="Output directory"
    )
    parser.add_argument(
        "--chunk-size", type=int, default=50000, help="Chunk size for processing"
    )

    args = parser.parse_args()

    # Configuration
    config = {"chunk_size": args.chunk_size, "log_level": "INFO", "random_seed": 42}

    # Initialize and run pipeline
    pipeline = EcommercePipeline(config)

    try:
        summary = pipeline.run_full_pipeline(
            input_file=args.input,
            n_rows=args.rows,
            generate_data=args.generate or not args.input,
            output_dir=args.output,
        )

        print("\n" + "=" * 80)
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print(
            f"Processed {summary['data_volumes']['input_rows']:,} rows in {summary['pipeline_execution']['total_time_minutes']:.1f} minutes"
        )
        print(f"Results saved to: {args.output}")

    except Exception as e:
        print(f"\nPipeline failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

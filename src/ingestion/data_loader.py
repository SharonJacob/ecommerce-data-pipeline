"""
High-Performance Data Ingestion Module

Handles chunked reading of large CSV files (100M+ rows) using Polars for optimal memory usage.
Converts data to Parquet format for faster subsequent processing.
"""

import os
import time
from pathlib import Path
from typing import Any, Dict, Iterator

import polars as pl
from tqdm import tqdm


class DataIngestionPipeline:
    """Memory-efficient data ingestion for large datasets."""

    def __init__(self, chunk_size: int = 100000):
        """Initialize the ingestion pipeline.

        Args:
            chunk_size: Number of rows to process per chunk for memory efficiency
        """
        self.chunk_size = chunk_size
        self.processed_rows = 0
        self.start_time = None

    def read_csv_chunked(self, file_path: str, **kwargs) -> Iterator[pl.DataFrame]:
        """Read CSV file in chunks using Polars.

        Args:
            file_path: Path to the CSV file
            **kwargs: Additional arguments for pl.read_csv

        Yields:
            pl.DataFrame: Chunks of data
        """

        print(f"Starting chunked ingestion of {file_path}")
        print(f"Chunk size: {self.chunk_size:,} rows")

        self.start_time = time.time()

        # Default CSV reading parameters for messy data
        default_params = {
            "try_parse_dates": True,
            "ignore_errors": True,  # Handle parsing errors gracefully
            "null_values": ["", "NULL", "null", "NA", "N/A", "nan"],
        }

        # Update with user-provided parameters
        csv_params = {**default_params, **kwargs}

        # Use Polars lazy reading for memory efficiency
        try:
            # Read file to get total size estimate
            file_size = os.path.getsize(file_path)
            print(f"File size: {file_size / (1024**3):.2f} GB")

            # Read in batches using scan_csv with batches
            lazy_df = pl.scan_csv(file_path, **csv_params)

            # Get schema information
            sample_df = lazy_df.head(1000).collect()
            print(f"Detected schema: {sample_df.dtypes}")
            print(f"Column names: {sample_df.columns}")

            # Process in chunks using collect_all with row streaming
            batch_size = self.chunk_size
            offset = 0

            while True:
                try:
                    chunk = lazy_df.slice(offset, batch_size).collect()

                    if chunk.height == 0:
                        break

                    self.processed_rows += chunk.height
                    self._print_progress()

                    yield chunk
                    offset += batch_size

                except Exception as e:
                    print(f"Error processing chunk at offset {offset}: {e}")
                    break

        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            raise

    def profile_data(self, df: pl.DataFrame) -> Dict[str, Any]:
        """Generate data profiling information for a chunk."""

        profile = {
            "row_count": df.height,
            "column_count": df.width,
            "columns": df.columns,
            "dtypes": dict(zip(df.columns, [str(dtype) for dtype in df.dtypes])),
            "null_counts": {},
            "unique_counts": {},
            "memory_usage_mb": df.estimated_size() / (1024**2),
        }

        # Calculate null counts and unique counts for key columns
        for col in df.columns:
            try:
                profile["null_counts"][col] = df[col].null_count()

                # Only calculate unique counts for smaller datasets to avoid memory issues
                if df.height <= 100000:
                    profile["unique_counts"][col] = df[col].n_unique()

            except Exception as e:
                print(f"Warning: Could not profile column {col}: {e}")

        return profile

    def convert_to_parquet(
        self, csv_path: str, parquet_path: str, compression: str = "snappy"
    ) -> Dict[str, Any]:
        """Convert CSV to Parquet format for faster processing.

        Args:
            csv_path: Input CSV file path
            parquet_path: Output Parquet file path
            compression: Compression algorithm ('snappy', 'gzip', 'lz4')

        Returns:
            Dict with conversion statistics
        """

        print(f"Converting {csv_path} to Parquet format...")
        print(f"Output: {parquet_path}")

        start_time = time.time()
        total_rows = 0
        chunk_count = 0

        # Create output directory if it doesn't exist
        Path(parquet_path).parent.mkdir(parents=True, exist_ok=True)

        # Process and write in chunks to avoid memory issues
        parquet_parts = []

        for i, chunk in enumerate(self.read_csv_chunked(csv_path)):
            chunk_count += 1
            total_rows += chunk.height

            # Generate profile for first chunk
            if i == 0:
                profile = self.profile_data(chunk)
                print(f"Data profile: {profile}")

            # Write each chunk as a separate parquet file
            chunk_path = parquet_path.replace(".parquet", f"_part_{i:04d}.parquet")
            chunk.write_parquet(chunk_path, compression=compression, use_pyarrow=True)
            parquet_parts.append(chunk_path)

        # Combine all parts into single parquet file
        if len(parquet_parts) > 1:
            print(f"Combining {len(parquet_parts)} parquet parts...")

            # Read all parts and concatenate
            all_chunks = []
            for part_path in parquet_parts:
                chunk = pl.read_parquet(part_path)
                all_chunks.append(chunk)

            # Concatenate and write final file
            final_df = pl.concat(all_chunks)
            final_df.write_parquet(parquet_path, compression=compression)

            # Clean up part files
            for part_path in parquet_parts:
                os.remove(part_path)

        elif len(parquet_parts) == 1:
            # Rename single part to final name
            os.rename(parquet_parts[0], parquet_path)

        conversion_time = time.time() - start_time

        # Get final file sizes
        csv_size = os.path.getsize(csv_path) if os.path.exists(csv_path) else 0
        parquet_size = (
            os.path.getsize(parquet_path) if os.path.exists(parquet_path) else 0
        )

        stats = {
            "total_rows": total_rows,
            "chunk_count": chunk_count,
            "conversion_time_seconds": conversion_time,
            "csv_size_mb": csv_size / (1024**2),
            "parquet_size_mb": parquet_size / (1024**2),
            "compression_ratio": csv_size / parquet_size if parquet_size > 0 else 0,
            "processing_rate_rows_per_second": (
                total_rows / conversion_time if conversion_time > 0 else 0
            ),
        }

        print(f"Conversion completed!")
        print(f"Processed {total_rows:,} rows in {conversion_time:.1f} seconds")
        print(f"Rate: {stats['processing_rate_rows_per_second']:,.0f} rows/second")
        print(f"Size reduction: {stats['compression_ratio']:.1f}x")

        return stats

    def read_parquet_chunked(self, file_path: str) -> Iterator[pl.DataFrame]:
        """Read Parquet file in chunks.

        Args:
            file_path: Path to the Parquet file

        Yields:
            pl.DataFrame: Chunks of data
        """

        print(f"Reading Parquet file in chunks: {file_path}")

        # Use lazy loading for memory efficiency
        lazy_df = pl.scan_parquet(file_path)

        # Get total row count
        total_rows = lazy_df.select(pl.count()).collect().item()
        print(f"Total rows in Parquet file: {total_rows:,}")

        # Process in chunks
        offset = 0
        chunk_num = 0

        with tqdm(total=total_rows, desc="Reading Parquet") as pbar:
            while offset < total_rows:
                chunk = lazy_df.slice(offset, self.chunk_size).collect()

                if chunk.height == 0:
                    break

                yield chunk

                offset += chunk.height
                chunk_num += 1
                pbar.update(chunk.height)

    def _print_progress(self):
        """Print processing progress."""
        if self.start_time:
            elapsed = time.time() - self.start_time
            rate = self.processed_rows / elapsed if elapsed > 0 else 0
            print(
                f"Processed {self.processed_rows:,} rows in {elapsed:.1f}s "
                f"({rate:,.0f} rows/second)"
            )


# Example usage and testing
if __name__ == "__main__":
    # Test the ingestion pipeline
    ingestion = DataIngestionPipeline(chunk_size=50000)

    # Example: Convert a CSV to Parquet
    csv_file = "data/raw/sample_messy_data.csv"
    parquet_file = "data/processed/sample_data.parquet"

    if os.path.exists(csv_file):
        stats = ingestion.convert_to_parquet(csv_file, parquet_file)
        print(f"Conversion stats: {stats}")

        # Test reading the parquet file
        print("\nTesting Parquet reading...")
        for i, chunk in enumerate(ingestion.read_parquet_chunked(parquet_file)):
            print(f"Chunk {i}: {chunk.height} rows, {chunk.width} columns")
            if i >= 2:  # Only show first few chunks
                break
    else:
        print(f"CSV file {csv_file} not found. Generate sample data first.")

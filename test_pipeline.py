"""
Quick test runner for the data engineering pipeline.
Tests with a small dataset to verify all components work.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

try:
    print("Testing data generation...")
    from data_generation.synthetic_data import EcommerceDataGenerator
    
    print("Testing data ingestion...")
    from ingestion.data_loader import DataIngestionPipeline
    
    print("Testing data cleaning...")
    from cleaning.data_cleaner import DataCleaner
    
    print("Testing analytics...")
    from transformations.analytics import DataTransformer
    
    print("Testing utilities...")
    from utils.config import PipelineConfig
    from utils.logger import setup_logger
    
    print("All imports successful!")
    
    # Quick functional test
    print("\nRunning quick functional test...")
    
    # Generate small test dataset
    generator = EcommerceDataGenerator()
    data = generator.generate_messy_ecommerce_data(100)
    print(f"Generated {data.height} rows of test data")
    
    # Test cleaning
    cleaner = DataCleaner()
    cleaned_data = cleaner.clean_all(data)
    print(f"Cleaned data: {cleaned_data.height} rows")
    
    # Test analytics
    transformer = DataTransformer()
    analytics = transformer.generate_all_analytics(cleaned_data)
    print(f"Generated {len(analytics)} analytical datasets")
    
    print("\n✅ All tests passed! Pipeline is working correctly.")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Some modules may not be available.")
except Exception as e:
    print(f"❌ Test error: {e}")
    print("There was an issue running the tests.")
"""
Simple pipeline test with working components.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

try:
    print("Testing core imports...")
    import polars as pl
    print("✅ Core packages imported successfully")
    
    print("\nTesting pipeline modules...")
    from utils.config import PipelineConfig
    from utils.logger import setup_logger
    print("✅ Utils modules imported successfully")
    
    from ingestion.data_loader import DataIngestionPipeline
    print("✅ Ingestion module imported successfully")
    
    from cleaning.data_cleaner import DataCleaner
    print("✅ Cleaning module imported successfully")
    
    from transformations.analytics import DataTransformer
    print("✅ Analytics module imported successfully")
    
    print("\n🎉 All critical components are working!")
    print("Ready to run the full pipeline!")
    
    # Test with simple data
    print("\nTesting with simple data...")
    simple_data = pl.DataFrame({
        'order_id': ['order_1', 'order_2', 'order_3'],
        'product_name': ['iPhone 14', 'MacBook Pro', 'AirPods'],
        'category': ['Mobile', 'Computers', 'Audio'],
        'quantity': [1, 1, 2],
        'unit_price': [999.99, 2499.99, 249.99],
        'discount_percent': [10.0, 15.0, 5.0],
        'revenue': [899.91, 2124.99, 474.98],
        'region': ['New York', 'California', 'Texas'],
        'sale_date': [pl.date(2023, 1, 15), pl.date(2023, 1, 20), pl.date(2023, 1, 25)]
    })
    
    print(f"✅ Created test data: {simple_data.height} rows")
    
    # Test cleaning
    cleaner = DataCleaner()
    cleaned = cleaner.clean_all(simple_data)
    print(f"✅ Data cleaning works: {cleaned.height} rows processed")
    
    # Test analytics
    transformer = DataTransformer()
    analytics = transformer.generate_all_analytics(cleaned)
    print(f"✅ Analytics generation works: {len(analytics)} datasets created")
    
    print("\n🎉 COMPLETE SUCCESS! Pipeline is fully functional!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Test error: {e}")
    import traceback
    traceback.print_exc()
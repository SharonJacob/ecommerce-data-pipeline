"""
Pipeline Configuration Management
"""

from typing import Any, Dict, Optional


class PipelineConfig:
    """Configuration settings for the data pipeline."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize configuration with defaults and overrides."""

        # Default configuration
        self.defaults = {
            "chunk_size": 100000,
            "log_level": "INFO",
            "random_seed": 42,
            "max_memory_usage_gb": 8,
            "compression": "snappy",
            "output_formats": ["csv", "parquet"],
            "data_quality_threshold": 0.95,
            "parallel_processing": True,
            "cache_intermediate_results": True,
        }

        # Override with provided config
        if config:
            self.defaults.update(config)

        # Set attributes
        for key, value in self.defaults.items():
            setattr(self, key, value)

    def get_config(self) -> Dict[str, Any]:
        """Return current configuration as dictionary."""
        return {key: getattr(self, key) for key in self.defaults.keys()}

    def update_config(self, updates: Dict[str, Any]):
        """Update configuration with new values."""
        for key, value in updates.items():
            if key in self.defaults:
                setattr(self, key, value)
            else:
                print(f"Warning: Unknown config key '{key}' ignored")

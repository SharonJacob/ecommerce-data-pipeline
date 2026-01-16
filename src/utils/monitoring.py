"""
Memory and performance monitoring utilities.
"""

import time
from functools import wraps
from typing import Any, Dict

import psutil


def monitor_memory_usage(func):
    """Decorator to monitor memory usage of functions."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        process = psutil.Process()
        memory_before = process.memory_info().rss / (1024 * 1024)  # MB

        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()

        memory_after = process.memory_info().rss / (1024 * 1024)  # MB

        print(f"Function {func.__name__}:")
        print(f"  Memory before: {memory_before:.1f} MB")
        print(f"  Memory after: {memory_after:.1f} MB")
        print(f"  Memory delta: {memory_after - memory_before:+.1f} MB")
        print(f"  Execution time: {end_time - start_time:.2f} seconds")

        return result

    return wrapper


def get_system_info() -> Dict[str, Any]:
    """Get current system resource information."""
    return {
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
        "memory_available_gb": psutil.virtual_memory().available / (1024**3),
        "disk_usage_percent": psutil.disk_usage("/").percent,
    }

#!/usr/bin/env python3
"""
Code Cleanup Script

Python's equivalent to ESLint --fix with auto-cleanup features.
Removes unused imports, variables, and applies code formatting.
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd, description):
    """Run a command and print results."""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed")
            if result.stdout.strip():
                print(f"   Output: {result.stdout.strip()}")
        else:
            print(f"❌ {description} failed")
            if result.stderr.strip():
                print(f"   Error: {result.stderr.strip()}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False


def main():
    """Run comprehensive code cleanup."""
    print("🧹 Starting comprehensive code cleanup...")
    print("=" * 60)

    # Define paths to clean
    paths = ["src/", "tests/", "scripts/"]
    paths_str = " ".join(paths)

    # Get Python executable path
    python_exe = sys.executable

    # Step 1: Remove unused imports and variables
    autoflake_cmd = f'"{python_exe}" -m autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive {paths_str}'
    run_command(autoflake_cmd, "Removing unused imports and variables")

    # Step 2: Sort and organize imports
    isort_cmd = f'"{python_exe}" -m isort {paths_str}'
    run_command(isort_cmd, "Organizing imports")

    # Step 3: Format code
    black_cmd = f'"{python_exe}" -m black {paths_str} --line-length 88'
    run_command(black_cmd, "Formatting code with Black")

    # Step 4: Check for remaining issues
    print("\n📊 Final code quality check...")
    flake8_cmd = f'"{python_exe}" -m flake8 {paths_str} --max-line-length=88 --extend-ignore=E203,W503'
    result = run_command(flake8_cmd, "Running final linting check")

    # Step 5: Check for unused code
    vulture_cmd = f'"{python_exe}" -m vulture {paths_str} --min-confidence 80'
    run_command(vulture_cmd, "Checking for unused code")

    print("\n" + "=" * 60)
    if result:
        print("🎉 Code cleanup completed successfully!")
        print("📝 All files are now clean and properly formatted")
    else:
        print("⚠️  Code cleanup completed with some remaining issues")
        print("🔍 Check the output above for details")

    print("\nFiles cleaned:")
    for path in paths:
        if Path(path).exists():
            py_files = list(Path(path).rglob("*.py"))
            print(f"   📁 {path}: {len(py_files)} Python files")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Script to clear Django cache and remove all __pycache__ directories.
Run from the backend directory: python3 clear_cache.py
"""

import os
import shutil
import glob
from pathlib import Path


def clear_pycache():
    """Remove all __pycache__ directories."""
    count = 0
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(pycache_path)
                count += 1
                print(f"Removed: {pycache_path}")
            except Exception as e:
                print(f"Error removing {pycache_path}: {e}")
    
    print(f"\nTotal __pycache__ directories removed: {count}")


def clear_pyc_files():
    """Remove all .pyc files."""
    count = 0
    for file in glob.glob('**/*.pyc', recursive=True):
        try:
            os.remove(file)
            count += 1
            print(f"Removed: {file}")
        except Exception as e:
            print(f"Error removing {file}: {e}")
    
    print(f"\nTotal .pyc files removed: {count}")


def clear_django_cache():
    """Clear Django cache directory."""
    cache_dirs = [
        'media/CACHE',
        '.cache',
        'cache',
    ]
    
    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            try:
                shutil.rmtree(cache_dir)
                print(f"Removed cache directory: {cache_dir}")
            except Exception as e:
                print(f"Error removing {cache_dir}: {e}")
        else:
            print(f"Cache directory not found: {cache_dir}")


def clear_pytest_cache():
    """Remove .pytest_cache directory."""
    if os.path.exists('.pytest_cache'):
        try:
            shutil.rmtree('.pytest_cache')
            print("Removed: .pytest_cache")
        except Exception as e:
            print(f"Error removing .pytest_cache: {e}")


if __name__ == '__main__':
    print("=" * 50)
    print("Clearing Django cache and __pycache__ files")
    print("=" * 50)
    
    print("\n--- Clearing .pyc files ---")
    clear_pyc_files()
    
    print("\n--- Clearing __pycache__ directories ---")
    clear_pycache()
    
    print("\n--- Clearing Django cache directories ---")
    clear_django_cache()
    
    print("\n--- Clearing pytest cache ---")
    clear_pytest_cache()
    
    print("\n" + "=" * 50)
    print("Done!")
    print("=" * 50)
#!/usr/bin/env python3
"""
Generate and apply migration for MFA secret field.
Run from backend directory: python3 migrate_mfa.py
"""

import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("Creating migration for MFA field...")
result = subprocess.run(
    [sys.executable, "manage.py", "makemigrations", "accounts", "--name", "update_mfa_secret_length"],
    capture_output=True,
    text=True
)
print(result.stdout)
if result.stderr:
    print(result.stderr)

print("\nApplying migration...")
result = subprocess.run(
    [sys.executable, "manage.py", "migrate", "accounts"],
    capture_output=True,
    text=True
)
print(result.stdout)
if result.stderr:
    print(result.stderr)
    
print("\nDone!")
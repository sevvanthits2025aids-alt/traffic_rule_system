#!/usr/bin/env python3
import os
import sys

# Create base backend directory
backend_path = r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend"

try:
    os.makedirs(backend_path, exist_ok=True)
    os.makedirs(os.path.join(backend_path, "models"), exist_ok=True)
    os.makedirs(os.path.join(backend_path, "utils"), exist_ok=True)
    os.makedirs(os.path.join(backend_path, "routes"), exist_ok=True)
    os.makedirs(os.path.join(backend_path, "middleware"), exist_ok=True)
    print(f"✓ Directories created at {backend_path}")
    sys.exit(0)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

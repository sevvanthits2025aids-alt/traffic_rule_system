#!/usr/bin/env python3
"""
Complete Frontend Authentication System Setup
Creates all necessary React components and pages for authentication
"""

import os
from pathlib import Path

def create_directory_structure():
    """Create complete frontend directory structure"""
    
    base_path = Path(r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\frontend\src")
    
    # Create directories
    directories = [
        base_path / "services",
        base_path / "context",
        base_path / "hooks",
        base_path / "utils",
        base_path / "components" / "Auth",
        base_path / "components" / "Common",
        base_path / "components" / "Dashboard",
        base_path / "pages" / "auth",
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {directory}")

if __name__ == "__main__":
    create_directory_structure()
    print("\n✓ Frontend directory structure created successfully!")

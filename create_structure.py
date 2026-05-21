import os
import sys

# Create directory structure
base_path = r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend"

directories = [
    base_path,
    os.path.join(base_path, "models"),
    os.path.join(base_path, "utils"),
    os.path.join(base_path, "routes"),
    os.path.join(base_path, "middleware"),
]

for directory in directories:
    os.makedirs(directory, exist_ok=True)
    print(f"Created/verified: {directory}")

print("All directories created successfully!")

import os
import shutil
from datetime import datetime

# Source and target directories
source_dir = r"E:\Screenshots"
target_base = r"E:\OrganizedScreenshots"

# Create target directory if it doesn't exist
os.makedirs(target_base, exist_ok=True)

# Get all files in the source directory
for filename in os.listdir(source_dir):
    file_path = os.path.join(source_dir, filename)
    
    # Skip directories and non-files
    if not os.path.isfile(file_path):
        continue
    
    try:
        # Extract date from filename (assuming format: Screenshot_YYYY-MM-DD-*)
        if filename.startswith('Screenshot_') and '-' in filename:
            date_str = filename.split('_')[1].split('-', 3)[:3]  # Get YYYY, MM, DD
            year, month, _ = date_str
        # For IMG_YYYYMMDD_* format
        elif filename.startswith('IMG_') and '_' in filename:
            date_str = filename.split('_')[1][:8]  # Get YYYYMMDD
            year = date_str[:4]
            month = date_str[4:6]
        else:
            # Skip files that don't match expected patterns
            print(f"Skipping {filename} - Unknown format")
            continue
        
        # Create year and month directories if they don't exist
        year_dir = os.path.join(target_base, year)
        month_dir = os.path.join(year_dir, f"{year}-{month}")
        
        os.makedirs(month_dir, exist_ok=True)
        
        # Move the file
        shutil.move(file_path, os.path.join(month_dir, filename))
        print(f"Moved {filename} to {month_dir}")
        
    except Exception as e:
        print(f"Error processing {filename}: {e}")

print("Organization complete!")

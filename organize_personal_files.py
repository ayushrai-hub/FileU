import os
import shutil
from datetime import datetime

# Configuration
source_dir = r"E:\All.files.personal"
file_types = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.heic'],
    'Videos': ['.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm'],
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
    'Audio': ['.mp3', '.wav', '.m4a', '.flac', '.aac'],
    'Others': []  # For any file types not in above categories
}

def get_file_category(extension):
    for category, extensions in file_types.items():
        if extension.lower() in extensions:
            return category
    return 'Others'

def get_date_range(mtime):
    # Convert timestamp to datetime
    file_date = datetime.fromtimestamp(mtime)
    year = file_date.year
    month = file_date.month
    
    # Calculate 6-month period
    period = 1 if month <= 6 else 2
    start_month = 1 if period == 1 else 7
    end_month = 6 if period == 1 else 12
    
    return f"{year}-{start_month:02d}_to_{year}-{end_month:02d}"

def organize_files():
    # Walk through all files in the source directory
    for root, dirs, files in os.walk(source_dir):
        # Skip the target directories we create
        if any(folder in root for folder in file_types.keys()):
            continue
            
        for filename in files:
            file_path = os.path.join(root, filename)
            
            # Skip if it's a directory
            if not os.path.isfile(file_path):
                continue
                
            try:
                # Get file info
                _, ext = os.path.splitext(filename)
                mtime = os.path.getmtime(file_path)
                
                # Skip the script file itself
                if ext.lower() == '.py' and 'organize' in filename.lower():
                    continue
                
                # Get category and date range
                category = get_file_category(ext)
                date_range = get_date_range(mtime)
                
                # Create target directory
                target_dir = os.path.join(source_dir, category, date_range)
                os.makedirs(target_dir, exist_ok=True)
                
                # Move the file
                shutil.move(file_path, os.path.join(target_dir, filename))
                print(f"Moved {filename} to {target_dir}")
                
            except Exception as e:
                print(f"Error processing {file_path}: {e}")

if __name__ == "__main__":
    print("Starting file organization...")
    organize_files()
    print("File organization complete!")

import os
import shutil
from datetime import datetime

# Configuration
source_dir = "D:\\"
exclude_dirs = ['System Volume Information', '$RECYCLE.BIN', 'Windows']
exclude_extensions = ['.py', '.js', '.java', '.c', '.cpp', '.h', '.hpp', '.cs', '.php', 
                     '.html', '.css', '.json', '.xml', '.sql', '.db', '.exe', '.msi', 
                     '.dll', '.sys', '.tmp']

file_types = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.heic', '.svg'],
    'Videos': ['.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.3gp'],
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv'],
    'Audio': ['.mp3', '.wav', '.m4a', '.flac', '.aac', '.ogg', '.wma'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'],
    'Others': []
}

def get_file_category(extension):
    for category, extensions in file_types.items():
        if extension.lower() in extensions:
            return category
    return 'Others'

def get_date_range(mtime):
    file_date = datetime.fromtimestamp(mtime)
    year = file_date.year
    month = file_date.month
    # Calculate 2-month period (1-2, 3-4, etc.)
    period = (month - 1) // 2 + 1
    start_month = (period - 1) * 2 + 1
    end_month = min(start_month + 1, 12)
    return f"{year}-{start_month:02d}_to_{year}-{end_month:02d}"

def should_skip(path):
    # Skip system/hidden files and directories
    if os.path.basename(path).startswith('.') or os.path.basename(path).startswith('~$'):
        return True
    
    # Skip excluded directories
    for excluded in exclude_dirs:
        if excluded.lower() in path.lower():
            return True
    
    # Skip files with excluded extensions
    _, ext = os.path.splitext(path)
    if ext.lower() in exclude_extensions:
        return True
    
    return False

def organize_files():
    total_files = 0
    organized_files = 0
    
    for root, dirs, files in os.walk(source_dir, topdown=True):
        # Skip excluded directories
        dirs[:] = [d for d in dirs if not should_skip(os.path.join(root, d))]
        
        for filename in files:
            file_path = os.path.join(root, filename)
            
            # Skip if it's a directory or should be excluded
            if not os.path.isfile(file_path) or should_skip(file_path):
                continue
                
            try:
                # Get file info
                _, ext = os.path.splitext(filename)
                mtime = os.path.getmtime(file_path)
                
                # Skip if no extension
                if not ext:
                    continue
                    
                # Get category and date range
                category = get_file_category(ext)
                date_range = get_date_range(mtime)
                
                # Get relative path to preserve structure
                rel_path = os.path.relpath(root, source_dir)
                if rel_path == '.':
                    rel_path = ''
                
                # Create target directory
                target_dir = os.path.join(
                    source_dir,
                    "Organized_Files",
                    category,
                    date_range,
                    rel_path
                )
                os.makedirs(target_dir, exist_ok=True)
                
                # Skip if source and destination are the same
                if os.path.dirname(file_path) == target_dir:
                    continue
                
                # Handle duplicate filenames
                dest_path = os.path.join(target_dir, filename)
                counter = 1
                name, ext = os.path.splitext(filename)
                while os.path.exists(dest_path):
                    dest_path = os.path.join(target_dir, f"{name}_{counter}{ext}")
                    counter += 1
                
                # Move the file
                shutil.move(file_path, dest_path)
                print(f"Moved {filename} to {target_dir}")
                organized_files += 1
                
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
            
            total_files += 1
            if total_files % 100 == 0:
                print(f"Processed {total_files} files...")
    
    print(f"\nOrganization complete! Processed {total_files} files, organized {organized_files} files.")

if __name__ == "__main__":
    print("Starting file organization...")
    print("This will organize files by type and date range (2-month periods).")
    print(f"Organized files will be in {os.path.join(source_dir, 'Organized_Files')}")
    input("Press Enter to continue or Ctrl+C to cancel...")
    organize_files()

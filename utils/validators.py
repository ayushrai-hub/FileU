"""
Validation utilities for file operations.
Ensures safety before any file operations.
"""

import shutil
from pathlib import Path
from typing import Optional, Tuple

import config


def validate_directories(root_dir: Path, target_dir: Path) -> Tuple[bool, Optional[str]]:
    """
    Validate that source and target directories are safe to use.
    
    Args:
        root_dir: Source directory to scan
        target_dir: Target directory for organized files
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if root directory exists
    if not root_dir.exists():
        return False, f"Root directory does not exist: {root_dir}"
    
    if not root_dir.is_dir():
        return False, f"Root path is not a directory: {root_dir}"
    
    # Check if root and target are the same
    try:
        if root_dir.resolve() == target_dir.resolve():
            return False, "Root and target directories cannot be the same"
        
        # Check if target is inside root
        if target_dir.resolve().is_relative_to(root_dir.resolve()):
            return False, "Target directory cannot be inside root directory"
    except (OSError, ValueError):
        pass  # Some edge cases with path resolution
    
    # Check available disk space on target drive (important for cross-drive operations)
    # On Windows, root_dir and target_dir may be on different drives (C:, D:, etc.)
    try:
        # Check target drive space (where files will be written)
        target_space = shutil.disk_usage(target_dir).free
        if target_space < config.MIN_FREE_SPACE:
            return False, f"Insufficient disk space on target drive. Required: {config.MIN_FREE_SPACE} bytes, Available: {target_space} bytes"
        
        # Also check root drive space for safety (files may be copied there temporarily)
        root_space = shutil.disk_usage(root_dir).free
        if root_space < config.MIN_FREE_SPACE:
            return False, f"Insufficient disk space on root drive. Required: {config.MIN_FREE_SPACE} bytes, Available: {root_space} bytes"
    except OSError as e:
        return False, f"Cannot check disk space: {e}"
    
    # Check path length (Windows limitation)
    if len(str(target_dir)) > config.MAX_PATH_LENGTH:
        return False, f"Target path exceeds maximum length ({config.MAX_PATH_LENGTH}): {len(str(target_dir))}"
    
    return True, None


def validate_file_path(file_path: Path) -> Tuple[bool, Optional[str]]:
    """
    Validate that a file path is safe for operations.
    
    Args:
        file_path: Path to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file_path.exists():
        return False, f"File does not exist: {file_path}"
    
    if not file_path.is_file():
        return False, f"Path is not a file: {file_path}"
    
    # Check path length
    if len(str(file_path)) > config.MAX_PATH_LENGTH:
        return False, f"File path exceeds maximum length ({config.MAX_PATH_LENGTH}): {len(str(file_path))}"
    
    try:
        # Try to get file size
        size = file_path.stat().st_size
        if size < 0:
            return False, "Invalid file size"
    except OSError as e:
        return False, f"Cannot access file: {e}"
    
    return True, None


def should_ignore_file(file_path: Path) -> bool:
    """
    Check if a file should be ignored based on extension or name.
    
    Args:
        file_path: Path to check
        
    Returns:
        True if file should be ignored
    """
    # Check extension
    if file_path.suffix.lower() in config.IGNORE_EXTENSIONS:
        return True
    
    # Check if it's a hidden file (starts with .)
    if file_path.name.startswith('.'):
        return True
    
    return False


def should_ignore_directory(dir_path: Path) -> bool:
    """
    Check if a directory should be ignored.
    
    Args:
        dir_path: Directory path to check
        
    Returns:
        True if directory should be ignored
    """
    dir_name = dir_path.name
    
    # Case-insensitive check
    for ignore_folder in config.IGNORE_FOLDERS:
        if dir_name.lower() == ignore_folder.lower():
            return True
    
    return False

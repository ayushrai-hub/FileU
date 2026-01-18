"""
Configuration module for Safe File Organizer.
All paths and settings are configurable here.
"""

from pathlib import Path
from typing import List, Set

# ============================
# CORE SETTINGS
# ============================

# Safety settings - DRY_RUN is default for safety
DRY_RUN: bool = True
ENABLE_MOVE: bool = False  # Must be explicitly enabled for live operations

# Paths
ROOT_DIRECTORY: Path = Path.home() / "Downloads"  # Default source directory
TARGET_DIRECTORY: Path = Path.home() / "OrganizedFiles"  # Default target directory
LOG_DIRECTORY: Path = Path(__file__).parent / "logs"  # Logs relative to project root

# ============================
# FILE ORGANIZATION SETTINGS
# ============================

# File type categories
FILE_CATEGORIES: dict = {
    "Documents": {".pdf", ".docx", ".doc", ".txt", ".pptx", ".ppt", ".xlsx", ".xls", ".odt", ".rtf"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico", ".tiff", ".tif"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".3gp"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma", ".opus"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso"},
    "Code": {".py", ".js", ".cpp", ".c", ".java", ".html", ".css", ".json", ".xml", ".yaml", ".yml", ".sh", ".bat", ".ps1", ".sql"},
    "Others": set()  # Fallback category
}

# Size buckets (in bytes)
SIZE_BUCKETS: dict = {
    "Small": 10 * 1024 * 1024,  # < 10 MB
    "Medium": 500 * 1024 * 1024,  # 10 MB - 500 MB
    "Large": float('inf')  # > 500 MB
}

# ============================
# IGNORE SETTINGS
# ============================

# System folders to ignore (case-insensitive)
IGNORE_FOLDERS: Set[str] = {
    ".git", ".svn", ".hg", ".bzr",
    "__pycache__", ".pytest_cache", ".mypy_cache",
    "node_modules", ".venv", "venv", "env",
    ".DS_Store", "Thumbs.db", ".Trash", "Trash",
    "System Volume Information", "$RECYCLE.BIN", "RECYCLER",
    "AppData", "Library", "Application Support"
}

# File extensions to skip (hidden files, system files)
IGNORE_EXTENSIONS: Set[str] = {
    ".tmp", ".temp", ".log", ".lock", ".swp", ".swo", ".DS_Store"
}

# ============================
# HASH SETTINGS
# ============================

HASH_ALGORITHM: str = "sha256"  # For file verification
HASH_CHUNK_SIZE: int = 8192 * 1024  # 8MB chunks for streaming (memory efficient)

# ============================
# LOGGING SETTINGS
# ============================

LOG_FILE_HUMAN: str = "operations.log"
LOG_FILE_JSON: str = "operations.json"
LOG_LEVEL: str = "INFO"

# ============================
# VALIDATION
# ============================

# Minimum free disk space required (in bytes) - 1GB
MIN_FREE_SPACE: int = 1024 * 1024 * 1024

# Maximum file path length (Windows limit is ~260, we use 240 for safety)
MAX_PATH_LENGTH: int = 240

"""
File scanner module for recursive directory scanning.
Captures file metadata including paths, sizes, dates, and MIME types.
"""

import mimetypes
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import config
from utils import validators


@dataclass
class FileMetadata:
    """Metadata for a scanned file."""
    path: Path
    extension: str
    size: int
    created_time: Optional[datetime]
    modified_time: Optional[datetime]
    mime_type: Optional[str]


class FileScanner:
    """Recursive file scanner with ignore list support."""
    
    def __init__(self, root_dir: Path, logger=None):
        """
        Initialize scanner.
        
        Args:
            root_dir: Root directory to scan
            logger: Optional logger instance
        """
        self.root_dir = root_dir.resolve()
        self.logger = logger
        self.scanned_files: List[FileMetadata] = []
        self.error_count = 0
        self.skip_count = 0
    
    def scan(self) -> List[FileMetadata]:
        """
        Recursively scan the root directory for files.
        
        Returns:
            List of FileMetadata objects
        """
        if self.logger:
            self.logger.log_info(f"Starting scan of: {self.root_dir}")
        
        self.scanned_files = []
        self.error_count = 0
        self.skip_count = 0
        
        try:
            self._scan_directory(self.root_dir)
        except KeyboardInterrupt:
            if self.logger:
                self.logger.log_error("Scan interrupted by user")
            raise
        except Exception as e:
            if self.logger:
                self.logger.log_error(f"Scan failed with error: {e}")
            raise
        
        if self.logger:
            self.logger.log_info(
                f"Scan complete: {len(self.scanned_files)} files found, "
                f"{self.skip_count} skipped, {self.error_count} errors"
            )
        
        return self.scanned_files
    
    def _scan_directory(self, directory: Path):
        """
        Recursively scan a directory.
        
        Args:
            directory: Directory to scan
        """
        # Check if directory should be ignored
        if validators.should_ignore_directory(directory):
            if self.logger:
                self.logger.log_info(f"Skipping ignored directory: {directory}")
            self.skip_count += 1
            return
        
        try:
            # Iterate over directory entries
            entries = list(directory.iterdir())
        except (PermissionError, OSError) as e:
            if self.logger:
                self.logger.log_warning(f"Cannot access directory {directory}: {e}")
            self.error_count += 1
            return
        
        for entry in entries:
            try:
                if entry.is_file():
                    # Check if file should be ignored
                    if validators.should_ignore_file(entry):
                        self.skip_count += 1
                        continue
                    
                    # Validate file path
                    is_valid, error_msg = validators.validate_file_path(entry)
                    if not is_valid:
                        if self.logger:
                            self.logger.log_warning(f"Skipping invalid file {entry}: {error_msg}")
                        self.error_count += 1
                        continue
                    
                    # Extract metadata
                    metadata = self._extract_metadata(entry)
                    if metadata:
                        self.scanned_files.append(metadata)
                    
                elif entry.is_dir():
                    # Recursively scan subdirectories
                    self._scan_directory(entry)
                    
            except (OSError, PermissionError) as e:
                if self.logger:
                    self.logger.log_warning(f"Error processing {entry}: {e}")
                self.error_count += 1
                continue
            except Exception as e:
                if self.logger:
                    self.logger.log_error(f"Unexpected error processing {entry}: {e}")
                self.error_count += 1
                continue
    
    def _extract_metadata(self, file_path: Path) -> Optional[FileMetadata]:
        """
        Extract metadata from a file.
        
        Args:
            file_path: Path to file
            
        Returns:
            FileMetadata object or None on error
        """
        try:
            stat_info = file_path.stat()
            
            # Get file size
            size = stat_info.st_size
            
            # Get timestamps
            try:
                # Created time (platform-specific)
                created_time = datetime.fromtimestamp(stat_info.st_birthtime)
            except (AttributeError, OSError):
                # Fallback to modified time if birthtime not available
                created_time = None
            
            modified_time = datetime.fromtimestamp(stat_info.st_mtime)
            
            # Get extension (lowercase)
            extension = file_path.suffix.lower()
            
            # Get MIME type
            mime_type, _ = mimetypes.guess_type(str(file_path))
            
            return FileMetadata(
                path=file_path,
                extension=extension,
                size=size,
                created_time=created_time,
                modified_time=modified_time,
                mime_type=mime_type
            )
            
        except (OSError, AttributeError) as e:
            if self.logger:
                self.logger.log_warning(f"Failed to extract metadata for {file_path}: {e}")
            return None

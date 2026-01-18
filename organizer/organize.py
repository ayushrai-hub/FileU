"""
File organization module.
Organizes files by type, date, and size.
Implements safe copy-verify-move workflow.
"""

import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple

import config
from scanner.scan import FileMetadata
from utils import hashing, validators


class FileOrganizer:
    """Organizes files into categorized directory structure."""
    
    def __init__(self, target_dir: Path, logger=None, dry_run: bool = True):
        """
        Initialize organizer.
        
        Args:
            target_dir: Target directory for organized files
            logger: Optional logger instance
            dry_run: Whether to run in dry-run mode (no actual moves)
        """
        self.target_dir = target_dir.resolve()
        self.logger = logger
        self.dry_run = dry_run
        self.stats = {
            "scanned": 0,
            "organized": 0,
            "skipped": 0,
            "errors": 0,
            "copied": 0,
            "moved": 0
        }
    
    def organize_files(self, files: list[FileMetadata]) -> Dict[str, int]:
        """
        Organize a list of files into target directory structure.
        
        Args:
            files: List of FileMetadata objects
            
        Returns:
            Dictionary with operation statistics
        """
        if self.logger:
            mode_str = "[DRY RUN] " if self.dry_run else "[LIVE] "
            self.logger.log_info(f"{mode_str}Starting organization of {len(files)} files to {self.target_dir}")
        
        # Reset stats
        self.stats = {
            "scanned": len(files),
            "organized": 0,
            "skipped": 0,
            "errors": 0,
            "copied": 0,
            "moved": 0
        }
        
        # Create target directory structure
        if not self.dry_run:
            self.target_dir.mkdir(parents=True, exist_ok=True)
        
        # Organize each file
        for file_meta in files:
            try:
                self._organize_file(file_meta)
            except KeyboardInterrupt:
                if self.logger:
                    self.logger.log_error("Organization interrupted by user")
                raise
            except Exception as e:
                if self.logger:
                    self.logger.log_error(f"Critical error organizing {file_meta.path}: {e}")
                self.stats["errors"] += 1
                # In safety-first mode, stop on critical errors
                if not self.dry_run:
                    if self.logger:
                        self.logger.log_error("Stopping due to critical error (safety mode)")
                    break
        
        if self.logger:
            mode_str = "[DRY RUN] " if self.dry_run else "[LIVE] "
            self.logger.log_info(
                f"{mode_str}Organization complete: {self.stats['organized']} organized, "
                f"{self.stats['skipped']} skipped, {self.stats['errors']} errors"
            )
        
        return self.stats
    
    def _organize_file(self, file_meta: FileMetadata):
        """
        Organize a single file.
        
        Args:
            file_meta: FileMetadata object
        """
        source_path = file_meta.path
        
        # Determine organization strategy (ByType, ByDate, or BySize)
        # For this implementation, we use ByType as primary
        # Files are organized once in ByType, other categorizations use index
        
        # Get category by type
        category = self._get_category_by_type(file_meta.extension)
        
        # Build target path: TARGET/ByType/Category/filename
        target_type_dir = self.target_dir / "ByType" / category
        
        # Handle filename conflicts
        target_path = self._get_unique_path(target_type_dir, source_path.name)
        
        # Verify source still exists
        if not source_path.exists():
            if self.logger:
                self.logger.log_warning(f"Source file no longer exists: {source_path}")
            self.stats["skipped"] += 1
            return
        
        # Perform operation (dry-run or live)
        if self.dry_run:
            # Dry run: just log the operation
            if self.logger:
                self.logger.log_operation(
                    operation_type="DRY_RUN_MOVE",
                    original_path=source_path,
                    new_path=target_path,
                    dry_run=True,
                    success=True
                )
            self.stats["organized"] += 1
        else:
            # Live mode: Copy → Verify → Move
            success = self._safe_move_file(source_path, target_path)
            if success:
                self.stats["organized"] += 1
            else:
                self.stats["errors"] += 1
    
    def _get_category_by_type(self, extension: str) -> str:
        """
        Get file category based on extension.
        
        Args:
            extension: File extension (with dot, e.g., ".pdf")
            
        Returns:
            Category name
        """
        for category, extensions in config.FILE_CATEGORIES.items():
            if extension in extensions:
                return category
        return "Others"  # Fallback
    
    def _get_category_by_date(self, file_meta: FileMetadata) -> str:
        """
        Get date category (year-based) from file metadata.
        
        Args:
            file_meta: FileMetadata object
            
        Returns:
            Year string (e.g., "2024")
        """
        # Use created_time if available, else modified_time
        date_to_use = file_meta.created_time if file_meta.created_time else file_meta.modified_time
        
        if date_to_use:
            return str(date_to_use.year)
        else:
            return "Unknown"
    
    def _get_category_by_size(self, size: int) -> str:
        """
        Get size category bucket.
        
        Args:
            size: File size in bytes
            
        Returns:
            Size bucket name (Small, Medium, Large)
        """
        if size < config.SIZE_BUCKETS["Small"]:
            return "Small"
        elif size < config.SIZE_BUCKETS["Medium"]:
            return "Medium"
        else:
            return "Large"
    
    def _get_unique_path(self, target_dir: Path, filename: str) -> Path:
        """
        Get a unique path for a file, handling name conflicts.
        
        Args:
            target_dir: Target directory
            filename: Original filename
            
        Returns:
            Unique Path object
        """
        target_path = target_dir / filename
        
        # If file doesn't exist, return as-is
        if not target_path.exists():
            return target_path
        
        # Handle conflicts: append (1), (2), etc.
        stem = target_path.stem
        suffix = target_path.suffix
        counter = 1
        
        while target_path.exists():
            new_name = f"{stem} ({counter}){suffix}"
            target_path = target_dir / new_name
            counter += 1
        
        return target_path
    
    def _safe_move_file(self, source_path: Path, target_path: Path) -> bool:
        """
        Safely move a file using copy → verify → move workflow.
        
        Args:
            source_path: Source file path
            target_path: Target file path
            
        Returns:
            True if successful, False otherwise
        """
        # Step 1: Create target directory
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Step 2: Copy file
        try:
            if self.logger:
                self.logger.log_operation(
                    operation_type="COPY",
                    original_path=source_path,
                    new_path=target_path,
                    dry_run=False,
                    success=True
                )
            shutil.copy2(source_path, target_path)
            self.stats["copied"] += 1
        except (OSError, shutil.Error) as e:
            error_msg = f"Copy failed: {e}"
            if self.logger:
                self.logger.log_operation(
                    operation_type="COPY",
                    original_path=source_path,
                    new_path=target_path,
                    dry_run=False,
                    success=False,
                    error_message=error_msg
                )
            return False
        
        # Step 3: Verify copy (hash comparison)
        if self.logger:
            self.logger.log_info(f"Verifying copy: {source_path.name}")
        
        source_hash = hashing.compute_file_hash(source_path)
        if source_hash is None:
            error_msg = "Failed to compute source file hash"
            if self.logger:
                self.logger.log_operation(
                    operation_type="VERIFY",
                    original_path=source_path,
                    new_path=target_path,
                    file_hash=None,
                    dry_run=False,
                    success=False,
                    error_message=error_msg
                )
            # Clean up failed copy
            try:
                target_path.unlink()
            except OSError:
                pass
            return False
        
        dest_hash = hashing.compute_file_hash(target_path)
        if dest_hash is None:
            error_msg = "Failed to compute destination file hash"
            if self.logger:
                self.logger.log_operation(
                    operation_type="VERIFY",
                    original_path=source_path,
                    new_path=target_path,
                    file_hash=source_hash,
                    dry_run=False,
                    success=False,
                    error_message=error_msg
                )
            # Clean up failed copy
            try:
                target_path.unlink()
            except OSError:
                pass
            return False
        
        # Verify hashes match
        if source_hash != dest_hash:
            error_msg = "Hash mismatch: copy verification failed"
            if self.logger:
                self.logger.log_operation(
                    operation_type="VERIFY",
                    original_path=source_path,
                    new_path=target_path,
                    file_hash=source_hash,
                    dry_run=False,
                    success=False,
                    error_message=error_msg
                )
            # Clean up failed copy
            try:
                target_path.unlink()
            except OSError:
                pass
            return False
        
        # Step 4: Hash verification successful - now move (delete original)
        # NOTE: According to requirements, we should MOVE after verification
        # But we keep original until verified, then remove it
        try:
            if self.logger:
                self.logger.log_operation(
                    operation_type="MOVE",
                    original_path=source_path,
                    new_path=target_path,
                    file_hash=source_hash,
                    dry_run=False,
                    success=True
                )
            # Remove original file (move is complete)
            source_path.unlink()
            self.stats["moved"] += 1
            return True
        except OSError as e:
            error_msg = f"Failed to remove original file after verification: {e}"
            if self.logger:
                self.logger.log_operation(
                    operation_type="MOVE",
                    original_path=source_path,
                    new_path=target_path,
                    file_hash=source_hash,
                    dry_run=False,
                    success=False,
                    error_message=error_msg
                )
            # Copy remains, original remains - system is safe but not fully moved
            return False

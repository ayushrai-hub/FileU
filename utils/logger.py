"""
Logging utilities for operations tracking.
Provides both human-readable and machine-readable (JSON) logs.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

import config


class OperationLogger:
    """Logger for file operations with dual output (text + JSON)."""
    
    def __init__(self, log_dir: Path):
        """
        Initialize logger.
        
        Args:
            log_dir: Directory for log files
        """
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup human-readable logger
        self.logger = logging.getLogger("SafeFileOrganizer")
        self.logger.setLevel(getattr(logging, config.LOG_LEVEL))
        
        # Remove existing handlers to avoid duplicates
        self.logger.handlers.clear()
        
        # File handler for operations log
        log_file = self.log_dir / config.LOG_FILE_HUMAN
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Format
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        # JSON log file path
        self.json_log_file = self.log_dir / config.LOG_FILE_JSON
        self._initialize_json_log()
    
    def _initialize_json_log(self):
        """Initialize JSON log file if it doesn't exist."""
        if not self.json_log_file.exists():
            with open(self.json_log_file, 'w', encoding='utf-8') as f:
                json.dump([], f)
    
    def _append_json_entry(self, entry: Dict[str, Any]):
        """Append an entry to the JSON log file."""
        try:
            # Read existing entries
            if self.json_log_file.exists():
                with open(self.json_log_file, 'r', encoding='utf-8') as f:
                    entries = json.load(f)
            else:
                entries = []
            
            # Append new entry
            entries.append(entry)
            
            # Write back
            with open(self.json_log_file, 'w', encoding='utf-8') as f:
                json.dump(entries, f, indent=2, ensure_ascii=False)
        except (IOError, json.JSONDecodeError) as e:
            self.logger.warning(f"Failed to write JSON log entry: {e}")
    
    def log_operation(
        self,
        operation_type: str,
        original_path: Path,
        new_path: Optional[Path] = None,
        file_hash: Optional[str] = None,
        success: bool = True,
        error_message: Optional[str] = None,
        dry_run: bool = True
    ):
        """
        Log a file operation.
        
        Args:
            operation_type: Type of operation (e.g., "SCAN", "COPY", "MOVE", "SKIP")
            original_path: Original file path
            new_path: New file path (if applicable)
            file_hash: File hash (if computed)
            success: Whether operation succeeded
            error_message: Error message if failed
            dry_run: Whether this was a dry run
        """
        timestamp = datetime.now().isoformat()
        
        # Create log entry
        entry = {
            "timestamp": timestamp,
            "operation_type": operation_type,
            "original_path": str(original_path),
            "new_path": str(new_path) if new_path else None,
            "file_hash": file_hash,
            "success": success,
            "error_message": error_message,
            "dry_run": dry_run
        }
        
        # Append to JSON log
        self._append_json_entry(entry)
        
        # Human-readable log
        mode_str = "[DRY RUN] " if dry_run else "[LIVE] "
        status_str = "SUCCESS" if success else "FAILED"
        
        log_message = f"{mode_str}{operation_type} - {status_str} - {original_path}"
        if new_path:
            log_message += f" -> {new_path}"
        if file_hash:
            log_message += f" [Hash: {file_hash[:16]}...]"
        if error_message:
            log_message += f" | Error: {error_message}"
        
        if success:
            self.logger.info(log_message)
        else:
            self.logger.error(log_message)
    
    def log_info(self, message: str):
        """Log an info message."""
        self.logger.info(message)
    
    def log_warning(self, message: str):
        """Log a warning message."""
        self.logger.warning(message)
    
    def log_error(self, message: str):
        """Log an error message."""
        self.logger.error(message)

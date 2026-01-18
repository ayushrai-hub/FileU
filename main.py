#!/usr/bin/env python3
"""
Safe File Organizer - Main Entry Point

A production-ready file organization system with safety-first design.
Default mode: DRY RUN (no file modifications).
"""

import argparse
import sys
from pathlib import Path

import config
from organizer.organize import FileOrganizer
from scanner.scan import FileScanner
from utils import logger, validators


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Safe File Organizer - Organize files by type, date, and size",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry run (default - safe)
  python main.py --root ~/Downloads --target ~/OrganizedFiles

  # Live run (actual file operations)
  python main.py --root ~/Downloads --target ~/OrganizedFiles --live

Safety:
  - Default mode is DRY RUN (no file modifications)
  - Use --live flag to enable actual file operations
  - All operations are logged for reversibility
  - Copy + verify before move ensures data integrity
        """
    )
    
    parser.add_argument(
        "--root",
        type=Path,
        default=config.ROOT_DIRECTORY,
        help=f"Root directory to scan (default: {config.ROOT_DIRECTORY})"
    )
    
    parser.add_argument(
        "--target",
        type=Path,
        default=config.TARGET_DIRECTORY,
        help=f"Target directory for organized files (default: {config.TARGET_DIRECTORY})"
    )
    
    parser.add_argument(
        "--live",
        action="store_true",
        default=False,
        help="Enable live mode (default: dry-run mode). WARNING: This will move files!"
    )
    
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=config.LOG_DIRECTORY,
        help=f"Log directory (default: {config.LOG_DIRECTORY})"
    )
    
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_arguments()
    
    # Determine mode
    dry_run = not args.live
    
    # Print safety warnings
    print("=" * 70)
    print("Safe File Organizer")
    print("=" * 70)
    
    if dry_run:
        print("\n[SAFETY] Running in DRY-RUN mode - NO files will be modified")
        print("         Use --live flag to enable actual file operations\n")
    else:
        print("\n[WARNING] LIVE MODE ENABLED - Files will be moved!")
        print("          Press Ctrl+C to cancel (within 5 seconds)...")
        try:
            import time
            time.sleep(5)
        except KeyboardInterrupt:
            print("\nCancelled by user. Exiting safely.")
            sys.exit(0)
        print("\nProceeding with live operations...\n")
    
    # Resolve paths
    root_dir = args.root.resolve()
    target_dir = args.target.resolve()
    
    # Validate directories
    print(f"Validating directories...")
    is_valid, error_msg = validators.validate_directories(root_dir, target_dir)
    if not is_valid:
        print(f"ERROR: {error_msg}")
        sys.exit(1)
    
    print(f"Root directory:   {root_dir}")
    print(f"Target directory: {target_dir}")
    print(f"Log directory:    {args.log_dir}")
    print()
    
    # Initialize logger
    log_dir = args.log_dir
    log_dir.mkdir(parents=True, exist_ok=True)
    
    operation_logger = logger.OperationLogger(log_dir)
    
    # Log mode
    operation_logger.log_info(f"Starting Safe File Organizer")
    operation_logger.log_info(f"Mode: {'DRY RUN' if dry_run else 'LIVE'}")
    operation_logger.log_info(f"Root: {root_dir}")
    operation_logger.log_info(f"Target: {target_dir}")
    
    try:
        # Step 1: Scan files
        print("Step 1/2: Scanning files...")
        scanner = FileScanner(root_dir, logger=operation_logger)
        files = scanner.scan()
        
        if not files:
            print("No files found to organize.")
            operation_logger.log_warning("No files found in root directory")
            sys.exit(0)
        
        print(f"Found {len(files)} files to organize")
        print()
        
        # Step 2: Organize files
        print("Step 2/2: Organizing files...")
        organizer = FileOrganizer(target_dir, logger=operation_logger, dry_run=dry_run)
        stats = organizer.organize_files(files)
        
        # Print summary
        print()
        print("=" * 70)
        print("Summary")
        print("=" * 70)
        print(f"Files scanned:   {stats['scanned']}")
        print(f"Files organized: {stats['organized']}")
        print(f"Files skipped:   {stats['skipped']}")
        print(f"Errors:          {stats['errors']}")
        if not dry_run:
            print(f"Files copied:    {stats['copied']}")
            print(f"Files moved:     {stats['moved']}")
        print()
        print(f"Logs saved to: {log_dir}")
        print(f"  - {config.LOG_FILE_HUMAN} (human-readable)")
        print(f"  - {config.LOG_FILE_JSON} (machine-readable)")
        print()
        
        if dry_run:
            print("This was a DRY RUN. No files were modified.")
            print("Use --live flag to perform actual file operations.")
        else:
            print("File organization complete!")
            if stats['errors'] > 0:
                print(f"WARNING: {stats['errors']} errors occurred. Check logs for details.")
        
        operation_logger.log_info("Safe File Organizer completed successfully")
        
    except KeyboardInterrupt:
        print("\n\nOperation interrupted by user. Exiting safely...")
        operation_logger.log_error("Operation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nFATAL ERROR: {e}")
        operation_logger.log_error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

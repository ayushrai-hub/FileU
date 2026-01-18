"""
File hashing utilities with streaming support for large files.
Memory-efficient chunked hashing.
"""

import hashlib
from pathlib import Path
from typing import Optional

import config


def compute_file_hash(file_path: Path, algorithm: Optional[str] = None) -> Optional[str]:
    """
    Compute hash of a file using streaming (chunked) reading.
    Memory-efficient for large files.
    
    Args:
        file_path: Path to file
        algorithm: Hash algorithm (default: from config)
        
    Returns:
        Hexadecimal hash string, or None on error
    """
    if algorithm is None:
        algorithm = config.HASH_ALGORITHM
    
    if algorithm not in hashlib.algorithms_available:
        return None
    
    try:
        hash_obj = hashlib.new(algorithm)
        
        # Stream file in chunks to avoid loading entire file into memory
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(config.HASH_CHUNK_SIZE)
                if not chunk:
                    break
                hash_obj.update(chunk)
        
        return hash_obj.hexdigest()
    except (IOError, OSError) as e:
        print(f"Error computing hash for {file_path}: {e}")
        return None


def verify_file_copy(source_path: Path, destination_path: Path) -> bool:
    """
    Verify that a copied file matches the source by comparing hashes.
    
    Args:
        source_path: Original file path
        destination_path: Copied file path
        
    Returns:
        True if files match, False otherwise
    """
    if not source_path.exists() or not destination_path.exists():
        return False
    
    source_hash = compute_file_hash(source_path)
    dest_hash = compute_file_hash(destination_path)
    
    if source_hash is None or dest_hash is None:
        return False
    
    return source_hash == dest_hash

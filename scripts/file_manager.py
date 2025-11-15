#!/usr/bin/env python3
"""
File manager for handling file operations with metadata tracking.
Creates timestamped dump folders with operation info for extraction/update workflows.
"""

import os
import json
import shutil
from pathlib import Path
from datetime import datetime

from logger import log


class FileManager:
    """Manages file operations and metadata tracking for extraction/update operations."""
    
    def __init__(self, base_dir=None):
        """
        Initialize FileManager.
        
        Args:
            base_dir: Base directory for dumps (default: data/products)
        """
        if base_dir is None:
            # Default to data/products from project root
            base_dir = Path(__file__).parent.parent / "data" / "products"
        else:
            base_dir = Path(base_dir)
        
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        self.dump_dir = None
        self.operation = None
        self.sql_query = None
        self.product_ids = None
        self.file_count = 0
    
    def create_dump(self, operation, product_ids=None, sql_query=None):
        """
        Create a new timestamped dump directory with original/ and processed/ subdirectories.
        
        Args:
            operation: Description of operation (e.g., "extract_by_ids", "extract_batch")
            product_ids: List of product IDs (optional)
            sql_query: SQL query executed (optional)
        
        Returns:
            Path to the dump directory
        """
        now = datetime.now()
        timestamp = now.strftime("%Y-%m-%d-%H%M")
        
        dump_name = f"dump-{timestamp}"
        self.dump_dir = self.base_dir / dump_name
        
        # Handle collision by appending suffix
        counter = 1
        while self.dump_dir.exists():
            counter += 1
            self.dump_dir = self.base_dir / f"{dump_name}-{counter}"
        
        # Create main dump directory
        self.dump_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories: original/ and processed/
        self.original_dir = self.dump_dir / "original"
        self.processed_dir = self.dump_dir / "processed"
        self.original_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
        # Store operation metadata
        self.operation = operation
        self.product_ids = product_ids or []
        self.sql_query = sql_query
        self.file_count = 0
        
        return self.dump_dir
    
    def copy_original_to_processed(self):
        """
        Copy all files from original/ to processed/.
        
        Returns:
            Number of files copied
        """
        if self.dump_dir is None or not self.original_dir.exists():
            raise RuntimeError("No dump directory created or original directory not found.")
        
        file_count = 0
        for file_path in self.original_dir.glob('*'):
            if file_path.is_file():
                dest_path = self.processed_dir / file_path.name
                shutil.copy2(file_path, dest_path)
                file_count += 1
        
        return file_count
    
    def save_file(self, filename, content, is_markdown=True, to_processed=False):
        """
        Save a file to the dump directory (original/ or processed/).
        
        Args:
            filename: Name of the file
            content: File content
            is_markdown: Whether to save as .md (default: True)
            to_processed: If True, save to processed/ instead of original/ (default: False)
        
        Returns:
            Path to the saved file
        """
        if self.dump_dir is None:
            raise RuntimeError("No dump directory created. Call create_dump() first.")
        
        if is_markdown and not filename.endswith('.md'):
            filename += '.md'
        
        target_dir = self.processed_dir if to_processed else self.original_dir
        
        file_path = target_dir / filename
        file_path.write_text(content, encoding='utf-8')
        self.file_count += 1
        
        return file_path
    
    def save_info(self, additional_data=None):
        """
        Save operation metadata to info.json in the dump directory.
        
        Args:
            additional_data: Additional data to include in info (dict)
        
        Returns:
            Path to the info.json file
        """
        if self.dump_dir is None:
            raise RuntimeError("No dump directory created. Call create_dump() first.")
        
        info = {
            "timestamp": datetime.now().isoformat(),
            "operation": self.operation,
            "product_ids": self.product_ids,
            "sql_query": self.sql_query,
            "files_created": self.file_count,
            "dump_directory": str(self.dump_dir),
        }
        
        if additional_data:
            info.update(additional_data)
        
        info_path = self.dump_dir / "info.json"
        info_path.write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding='utf-8')
        
        return info_path
    
    def get_dump_dir(self):
        """Get the current dump directory path."""
        return self.dump_dir
    
    def get_latest_dump(self):
        """
        Get the latest dump directory.
        
        Returns:
            Path to the latest dump directory, or None if no dumps exist
        """
        if not self.base_dir.exists():
            return None
        
        dumps = sorted([d for d in self.base_dir.iterdir() if d.is_dir() and d.name.startswith('dump-')])
        return dumps[-1] if dumps else None

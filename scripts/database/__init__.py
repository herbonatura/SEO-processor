"""
Database operations for SEO-processor.
Handles connections, queries, updates, and file management for product data.
"""

from .db_manager import get_db_connection
from .query_manager import QueryManager
from .update_manager import UpdateManager
from .file_manager import FileManager

__all__ = [
    'get_db_connection',
    'QueryManager',
    'UpdateManager',
    'FileManager'
]

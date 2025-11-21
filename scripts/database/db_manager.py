#!/usr/bin/env python3
"""
Shared database utilities for SEO-processor.

Provides centralized database connection management to avoid duplication
across extract_products.py and update_products.py
"""

import os
import time
import mysql.connector
from dotenv import load_dotenv


def get_db_connection(max_retries=3, retry_delay=1):
    """
    Create and return MySQL database connection with retry logic.
    
    Centralizes database connection logic with automatic retry on transient failures.
    Configuration from .env file:
    - DB_HOST: Database host
    - DB_PORT: Database port (default: 3306)
    - DB_USER: Database user
    - DB_PASSWORD: Database password
    - DB_NAME: Database name
    
    Args:
        max_retries: Maximum number of connection attempts (default: 3)
        retry_delay: Delay in seconds between retries (default: 1)
    
    Returns:
        mysql.connector.MySQLConnection: Active database connection
    
    Raises:
        mysql.connector.Error: If all connection attempts fail
    """
    load_dotenv()
    
    config = {
        'host': os.getenv('DB_HOST'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD'),
        'database': os.getenv('DB_NAME')
    }
    
    last_error = None
    
    for attempt in range(1, max_retries + 1):
        try:
            conn = mysql.connector.connect(**config)
            return conn
        except mysql.connector.Error as e:
            last_error = e
            if attempt < max_retries:
                # Wait before retrying (exponential backoff could be used here)
                time.sleep(retry_delay)
            continue
    
    # If we get here, all retries failed
    raise mysql.connector.Error(
        f"Failed to connect to database after {max_retries} attempts. "
        f"Last error: {str(last_error)}"
    )

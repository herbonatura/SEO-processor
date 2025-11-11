#!/usr/bin/env python3
"""
Shared database utilities for SEO-processor.

Provides centralized database connection management to avoid duplication
across extract_products.py and update_products.py
"""

import os
import mysql.connector
from dotenv import load_dotenv


def get_db_connection():
    """
    Create and return MySQL database connection.
    
    Centralizes database connection logic to avoid duplication.
    Configuration from .env file:
    - DB_HOST: Database host
    - DB_PORT: Database port (default: 3306)
    - DB_USER: Database user
    - DB_PASSWORD: Database password
    - DB_NAME: Database name
    
    Returns:
        mysql.connector.MySQLConnection: Active database connection
    
    Raises:
        mysql.connector.Error: If connection fails
    """
    load_dotenv()
    
    config = {
        'host': os.getenv('DB_HOST'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD'),
        'database': os.getenv('DB_NAME')
    }
    
    return mysql.connector.connect(**config)

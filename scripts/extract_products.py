#!/usr/bin/env python3
"""
Extract product descriptions from OpenCart database and convert to Markdown.

This script:
1. Connects to the OpenCart MySQL database
2. Retrieves product descriptions from product_description table
3. Converts HTML content to Markdown for easier editing
4. Saves to scripts/data/products.md for manual review and optimization
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import mysql.connector
from markdownify import markdownify as md

# Add parent directory to path to import src modules
sys.path.append(str(Path(__file__).parent.parent))

def get_db_connection():
    """Create and return MySQL database connection."""
    load_dotenv()
    
    config = {
        'host': os.getenv('DB_HOST'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD'),
        'database': os.getenv('DB_NAME')
    }
    
    return mysql.connector.connect(**config)

def extract_products(limit=None):
    """
    Extract product descriptions from database.
    
    Args:
        limit: Maximum number of products to extract (None for all)
    
    Returns:
        List of product dictionaries
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = """
        SELECT 
            pd.product_id,
            pd.language_id,
            pd.name,
            pd.description,
            pd.meta_title,
            pd.meta_description,
            pd.meta_keyword,
            pd.tag
        FROM product_description pd
        ORDER BY pd.product_id
    """
    
    if limit:
        query += f" LIMIT {limit}"
    
    cursor.execute(query)
    products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return products

def convert_to_markdown(products):
    """
    Convert product data to Markdown format.
    
    Args:
        products: List of product dictionaries
    
    Returns:
        Markdown formatted string
    """
    markdown_content = "# OpenCart Products - SEO Optimization\n\n"
    markdown_content += "> Edit the content below to optimize for SEO.\n"
    markdown_content += "> After editing, run update_products.py to apply changes.\n\n"
    markdown_content += "---\n\n"
    
    for product in products:
        markdown_content += f"## Product ID: {product['product_id']} | Language: {product['language_id']}\n\n"
        
        # Product name
        markdown_content += f"### Name\n{product['name'] or ''}\n\n"
        
        # Description (convert HTML to Markdown)
        description = product['description'] or ''
        description_md = md(description).strip()
        markdown_content += f"### Description\n{description_md}\n\n"
        
        # Meta title
        markdown_content += f"### Meta Title\n{product['meta_title'] or ''}\n\n"
        
        # Meta description
        markdown_content += f"### Meta Description\n{product['meta_description'] or ''}\n\n"
        
        # Meta keywords
        markdown_content += f"### Meta Keywords\n{product['meta_keyword'] or ''}\n\n"
        
        # Tags
        markdown_content += f"### Tags\n{product['tag'] or ''}\n\n"
        
        markdown_content += "---\n\n"
    
    return markdown_content

def main():
    """Main execution function."""
    print("SEO-processor: Product Extraction")
    print("=" * 50)
    
    # Ask for limit
    limit_input = input("How many products to extract? (press Enter for all): ").strip()
    limit = int(limit_input) if limit_input else None
    
    print(f"\nExtracting products from database...")
    products = extract_products(limit)
    print(f"Found {len(products)} product(s)")
    
    print("Converting to Markdown...")
    markdown_content = convert_to_markdown(products)
    
    # Save to file
    output_path = Path(__file__).parent / "data" / "products.md"
    output_path.write_text(markdown_content, encoding='utf-8')
    
    print(f"\n✓ Products extracted to: {output_path}")
    print("\nNext steps:")
    print("1. Open scripts/data/products.md in VS Code")
    print("2. Use GitHub Copilot to optimize content for SEO")
    print("3. Run scripts/update_products.py to apply changes")

if __name__ == "__main__":
    main()

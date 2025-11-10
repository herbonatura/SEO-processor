#!/usr/bin/env python3
"""
Extract product descriptions from OpenCart database and convert to Markdown.

Extracts products by batch/limit and converts HTML content to Markdown for editing.

Usage:
    python scripts/extract_products.py          # Interactive mode (asks for limit)
    python scripts/extract_products.py 50       # Extract 50 products
"""

import os
import sys
import argparse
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
            pd.summary,
            pd.description,
            pd.meta_title,
            pd.meta_description,
            pd.meta_keyword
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

def extract_products_by_ids(product_ids):
    """
    Extract specific products by ID array from database.
    
    Args:
        product_ids: List of product IDs to extract
    
    Returns:
        List of product dictionaries
    
    Raises:
        ValueError: If product_ids is empty or not a list
    """
    if not product_ids or not isinstance(product_ids, (list, tuple)):
        raise ValueError("product_ids must be a non-empty list or tuple")
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Build placeholders for SQL IN clause
    placeholders = ','.join(['%s'] * len(product_ids))
    
    query = f"""
        SELECT 
            pd.product_id,
            pd.language_id,
            pd.name,
            pd.summary,
            pd.description,
            pd.meta_title,
            pd.meta_description,
            pd.meta_keyword
        FROM product_description pd
        WHERE pd.product_id IN ({placeholders})
        ORDER BY pd.product_id
    """
    
    cursor.execute(query, product_ids)
    products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return products

def slugify(text):
    """
    Convert text to URL-friendly slug.
    
    Args:
        text: Text to convert
    
    Returns:
        Slugified text
    """
    import re
    import unicodedata
    
    # Normalize unicode characters
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')
    
    # Convert to lowercase and replace spaces with hyphens
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '-', text)
    text = re.sub(r'-+', '-', text)
    text = text.strip('-')
    
    # Limit length
    return text[:100]

def convert_to_markdown(product):
    """
    Convert single product data to Markdown format.
    
    Args:
        product: Product dictionary
    
    Returns:
        Markdown formatted string
    """
    markdown_content = f"# {product['name'] or 'Unnamed Product'}\n\n"
    markdown_content += "> Edit the content below to optimize for SEO.\n"
    markdown_content += "> After editing, run update_products.py to apply changes.\n\n"
    markdown_content += "---\n\n"
    markdown_content += f"**Product ID:** {product['product_id']}\n\n"
    markdown_content += "---\n\n"
    
    # Product name (título del producto)
    markdown_content += f"## Name\n{product['name'] or ''}\n\n"
    
    # Product summary (breve resumen para SEO, visible al usuario)
    markdown_content += f"## Summary\n{product['summary'] or ''}\n\n"
    
    # Description (campo clave libre, estructura estándar)
    description = product['description'] or ''
    description_md = md(description).strip()
    markdown_content += f"## Description\n{description_md}\n\n"
    
    # Meta title (título de pestaña del navegador, <title>, vital para SEO)
    markdown_content += f"## Meta Title\n{product['meta_title'] or ''}\n\n"
    
    # Meta description (<meta name="description">, óptimo para Google SERP)
    markdown_content += f"## Meta Description\n{product['meta_description'] or ''}\n\n"
    
    # Meta keywords (keywords meta, óptimas para Google)
    markdown_content += f"## Meta Keywords\n{product['meta_keyword'] or ''}\n\n"
    
    # Hidden metadata for update script (using HTML comments)
    markdown_content += f"<!-- language_id: {product['language_id']} -->\n"
    
    return markdown_content

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Extract products by batch/limit from OpenCart database',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/extract_products.py          # Interactive (asks for limit)
  python scripts/extract_products.py 50       # Extract 50 products
        """
    )
    
    parser.add_argument(
        'limit',
        nargs='?',
        type=int,
        help='Maximum number of products to extract (default: interactive mode)'
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Get limit from args or ask interactively
    if args.limit is not None:
        limit = args.limit
    else:
        print("SEO-processor: Product Extraction by Batch")
        print("=" * 50)
        limit_input = input("\nHow many products to extract? (press Enter for all): ").strip()
        limit = int(limit_input) if limit_input else None
    
    if limit is not None and limit <= 0:
        print("❌ Limit must be greater than 0")
        sys.exit(1)
    
    print(f"\n📥 Extracting products from database...")
    
    try:
        products = extract_products(limit)
        
        if not products:
            print("❌ No products found")
            sys.exit(1)
        
        print(f"✅ Found {len(products)} product(s)\n")
        print("Converting to Markdown and saving individual files...")
        
        # Create output directory for products
        output_dir = Path(__file__).parent / "data" / "products"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        saved_files = []
        for product in products:
            # Generate filename from product name
            filename_base = slugify(product['name'] or f"product-{product['product_id']}")
            filename = f"{product['product_id']}-{filename_base}.md"
            
            # Convert to markdown
            markdown_content = convert_to_markdown(product)
            
            # Save to file (overwrite if exists)
            output_path = output_dir / filename
            output_path.write_text(markdown_content, encoding='utf-8')
            saved_files.append(filename)
            print(f"  ✓ {filename}")
        
        print(f"\n✅ {len(saved_files)} product file(s) created in: {output_dir}")
        print("\nNext steps:")
        print("1. Open individual product files in the output directory with VS Code")
        print("2. Use GitHub Copilot to optimize content for SEO")
        print("3. Run scripts/update_products.py to apply changes")
    
    except Exception as e:
        print(f"❌ Error during extraction: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

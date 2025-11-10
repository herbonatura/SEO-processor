#!/usr/bin/env python3
"""
Update OpenCart database with optimized product descriptions from Markdown.

Reads edited product Markdown files and updates the database with changes.

Usage:
    python scripts/update_products.py              # Interactive mode (asks for dry-run)
    python scripts/update_products.py --dry-run    # Preview changes (no database update)
    python scripts/update_products.py --apply      # Apply changes to database
"""

import os
import sys
import re
import argparse
from pathlib import Path
from dotenv import load_dotenv
import mysql.connector
import markdown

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

def parse_markdown_file(file_path):
    """
    Parse a single product Markdown file and extract product data.
    
    Args:
        file_path: Path to the product .md file
    
    Returns:
        Product dictionary with updated content
    """
    content = Path(file_path).read_text(encoding='utf-8')
    
    # Extract product ID from metadata
    product_id_match = re.search(r'\*\*Product ID:\*\* (\d+)', content)
    
    # Extract language ID from HTML comment
    language_id_match = re.search(r'<!-- language_id: (\d+) -->', content)
    
    if not product_id_match or not language_id_match:
        return None
    
    product = {
        'product_id': int(product_id_match.group(1)),
        'language_id': int(language_id_match.group(1)),
        'name': extract_field(content, 'Name'),
        'summary': extract_field(content, 'Summary'),
        'description': extract_field(content, 'Description'),
        'meta_title': extract_field(content, 'Meta Title'),
        'meta_description': extract_field(content, 'Meta Description'),
        'meta_keyword': extract_field(content, 'Meta Keywords'),
        'tag': extract_field(content, 'Tags')
    }
    
    return product

def parse_all_markdown_files(data_dir):
    """
    Parse all product Markdown files in the data directory.
    
    Args:
        data_dir: Path to the data directory
    
    Returns:
        List of product dictionaries
    """
    products = []
    md_files = sorted(Path(data_dir).glob('*.md'))
    
    for file_path in md_files:
        product = parse_markdown_file(file_path)
        if product:
            products.append(product)
    
    return products

def extract_field(content, field_name):
    """
    Extract field content from Markdown section.
    
    Args:
        content: Product section content
        field_name: Name of the field to extract
    
    Returns:
        Field content as string
    """
    pattern = rf'## {field_name}\n(.*?)(?=\n##|\Z)'
    match = re.search(pattern, content, re.DOTALL)
    
    if match:
        return match.group(1).strip()
    return ''

def convert_markdown_to_html(text):
    """
    Convert Markdown text to HTML.
    
    Args:
        text: Markdown formatted text
    
    Returns:
        HTML formatted text
    """
    if not text:
        return ''
    
    # Convert markdown to HTML
    html = markdown.markdown(text, extensions=['extra', 'nl2br'])
    return html

def update_database(products, dry_run=True):
    """
    Update product descriptions in the database.
    
    Args:
        products: List of product dictionaries
        dry_run: If True, only show what would be updated without applying changes
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    updated_count = 0
    
    for product in products:
        # Convert description markdown to HTML
        description_html = convert_markdown_to_html(product['description'])
        
        update_query = """
            UPDATE product_description
            SET 
                name = %s,
                summary = %s,
                description = %s,
                meta_title = %s,
                meta_description = %s,
                meta_keyword = %s,
                tag = %s
            WHERE product_id = %s AND language_id = %s
        """
        
        values = (
            product['name'],
            product['summary'],
            description_html,
            product['meta_title'],
            product['meta_description'],
            product['meta_keyword'],
            product['tag'],
            product['product_id'],
            product['language_id']
        )
        
        if dry_run:
            print(f"\n[DRY RUN] Would update Product ID {product['product_id']} (Language {product['language_id']}):")
            print(f"  Name: {product['name'][:50]}...")
            print(f"  Meta Title: {product['meta_title'][:50]}...")
        else:
            cursor.execute(update_query, values)
            updated_count += 1
            print(f"✓ Updated Product ID {product['product_id']} (Language {product['language_id']})")
    
    if not dry_run:
        conn.commit()
        print(f"\n✓ Successfully updated {updated_count} product(s)")
    else:
        print(f"\n[DRY RUN] Would update {len(products)} product(s)")
        print("Run with --apply flag to apply changes")
    
    cursor.close()
    conn.close()

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Update OpenCart database with optimized product descriptions from Markdown',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/update_products.py              # Interactive (asks for dry-run or apply)
  python scripts/update_products.py --dry-run    # Preview changes (no database update)
  python scripts/update_products.py --apply      # Apply changes to database
        """
    )
    
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview changes without updating database'
    )
    group.add_argument(
        '--apply',
        action='store_true',
        help='Apply changes to database'
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Check if products directory exists
    products_dir = Path(__file__).parent / "data" / "products"
    
    if not products_dir.exists():
        print(f"❌ Directory not found: {products_dir}")
        print("💡 Run scripts/extract_products.py first to extract products")
        sys.exit(1)
    
    print(f"📂 Reading from: {products_dir}\n")
    
    try:
        products = parse_all_markdown_files(products_dir)
        
        if not products:
            print("❌ No product files found in data/products directory")
            sys.exit(1)
        
        print(f"✅ Found {len(products)} product file(s) to update\n")
        
        # Determine mode
        if args.apply:
            dry_run = False
            print("⚠️  APPLYING CHANGES TO DATABASE\n")
            confirm = input("Are you sure? (type 'yes' to confirm): ").strip().lower()
            if confirm != 'yes':
                print("❌ Cancelled")
                sys.exit(0)
        elif args.dry_run:
            dry_run = True
            print("🔍 DRY RUN MODE - Previewing changes (no database update)\n")
        else:
            print("Select mode:")
            print("1. Preview changes (dry-run)")
            print("2. Apply changes to database")
            choice = input("\nChoice (1-2): ").strip()
            
            if choice == "1":
                dry_run = True
                print("\n🔍 DRY RUN MODE - Previewing changes\n")
            elif choice == "2":
                dry_run = False
                print("\n⚠️  APPLYING CHANGES TO DATABASE\n")
                confirm = input("Are you sure? (type 'yes' to confirm): ").strip().lower()
                if confirm != 'yes':
                    print("❌ Cancelled")
                    sys.exit(0)
            else:
                print("❌ Invalid choice")
                sys.exit(1)
        
        update_database(products, dry_run=dry_run)
        
        if dry_run:
            print("\n💡 To apply changes, run:")
            print("   python scripts/update_products.py --apply")
    
    except Exception as e:
        print(f"❌ Error during update: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

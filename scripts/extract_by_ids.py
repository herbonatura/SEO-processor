#!/usr/bin/env python3
"""
Extract products by ID array from OpenCart database.

Usage:
    python scripts/extract_by_ids.py 1,2,3,5
    python scripts/extract_by_ids.py --ids 1 2 3 5
    python scripts/extract_by_ids.py --json '[1, 2, 3, 5]'
"""

import os
import sys
import json
import argparse
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path to import src modules
sys.path.append(str(Path(__file__).parent.parent))

from extract_products import extract_products_by_ids, convert_to_markdown, slugify

def save_products_to_markdown(products, output_dir=None):
    """
    Save products to individual Markdown files.
    
    Args:
        products: List of product dictionaries
        output_dir: Directory to save files (default: scripts/data/products)
    
    Returns:
        Number of files saved
    """
    if output_dir is None:
        output_dir = Path(__file__).parent / "data" / "products"
    else:
        output_dir = Path(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    saved_count = 0
    for product in products:
        markdown_content = convert_to_markdown(product)
        
        filename_base = slugify(product['name'] or f"product-{product['product_id']}")
        filename = f"{product['product_id']}-{filename_base}.md"
        
        output_path = output_dir / filename
        output_path.write_text(markdown_content, encoding='utf-8')
        saved_count += 1
        print(f"  ✓ {filename}")
    
    return saved_count

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Extract products by ID array from OpenCart database',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/extract_by_ids.py 1,2,3,5
  python scripts/extract_by_ids.py --ids 1 2 3 5
  python scripts/extract_by_ids.py --json '[1, 2, 3, 5]'
  python scripts/extract_by_ids.py --ids 1 2 3 --output /path/to/output
        """
    )
    
    parser.add_argument(
        'ids',
        nargs='?',
        help='Comma-separated product IDs (e.g., 1,2,3,5)'
    )
    parser.add_argument(
        '--ids',
        dest='id_list',
        nargs='+',
        type=int,
        help='Product IDs as separate arguments (e.g., --ids 1 2 3 5)'
    )
    parser.add_argument(
        '--json',
        dest='json_ids',
        help='Product IDs as JSON array (e.g., --json "[1, 2, 3, 5]")'
    )
    parser.add_argument(
        '--output',
        '-o',
        help='Output directory for Markdown files'
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Parse product IDs from various input formats
    product_ids = []
    
    if args.json_ids:
        try:
            product_ids = json.loads(args.json_ids)
            if not isinstance(product_ids, list):
                print("❌ JSON input must be an array")
                sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON: {e}")
            sys.exit(1)
    
    elif args.id_list:
        product_ids = args.id_list
    
    elif args.ids:
        try:
            product_ids = [int(id_str.strip()) for id_str in args.ids.split(',')]
        except ValueError:
            print("❌ Invalid product IDs. Please provide numbers separated by commas")
            sys.exit(1)
    
    else:
        parser.print_help()
        sys.exit(1)
    
    # Remove duplicates and sort
    product_ids = sorted(set(product_ids))
    
    if not product_ids:
        print("❌ No valid product IDs provided")
        sys.exit(1)
    
    print(f"📥 Extracting {len(product_ids)} product(s): {product_ids}")
    print()
    
    try:
        # Extract products from database
        products = extract_products_by_ids(product_ids)
        
        if not products:
            print(f"❌ No products found with IDs: {product_ids}")
            sys.exit(1)
        
        print(f"✅ Found {len(products)} product(s) in database\n")
        print("Converting to Markdown and saving individual files...")
        
        # Save to files
        output_dir = Path(args.output) if args.output else None
        saved_count = save_products_to_markdown(products, output_dir)
        
        # Display results
        if output_dir is None:
            output_dir = Path(__file__).parent / "data" / "products"
        
        print(f"\n✅ {saved_count} product file(s) created in: {output_dir}")
        
        # Report missing IDs
        found_ids = {p['product_id'] for p in products}
        not_found_ids = set(product_ids) - found_ids
        
        if not_found_ids:
            print(f"⚠️  IDs not found in database: {sorted(not_found_ids)}")
        
        print("\nNext steps:")
        print("1. Open individual product files in the output directory")
        print("2. Use GitHub Copilot to optimize content for SEO")
        print("3. Run scripts/update_products.py to apply changes")
    
    except Exception as e:
        print(f"❌ Error during extraction: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

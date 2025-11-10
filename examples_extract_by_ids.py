#!/usr/bin/env python3
"""
Examples of how to use the extract_products_by_ids functionality.

This script demonstrates different ways to extract products by ID array.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from scripts.extract_products import extract_products_by_ids, convert_to_markdown, slugify

def example_1_basic_extraction():
    """Example 1: Basic extraction with a simple ID array."""
    print("=" * 60)
    print("Example 1: Basic Extraction")
    print("=" * 60 + "\n")
    
    try:
        # Define product IDs to extract
        product_ids = [1, 2, 3]
        
        print(f"Extracting products: {product_ids}")
        products = extract_products_by_ids(product_ids)
        
        print(f"✅ Found {len(products)} products:\n")
        for product in products:
            print(f"  - ID: {product['product_id']}, Name: {product['name']}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()

def example_2_process_markdown():
    """Example 2: Extract and convert to Markdown."""
    print("=" * 60)
    print("Example 2: Extract and Process Markdown")
    print("=" * 60 + "\n")
    
    try:
        product_ids = [1, 5]
        
        products = extract_products_by_ids(product_ids)
        
        for product in products:
            print(f"Product ID: {product['product_id']}")
            print(f"Name: {product['name']}\n")
            
            # Convert to Markdown format
            markdown = convert_to_markdown(product)
            print("Markdown content preview (first 300 chars):")
            print(markdown[:300] + "...\n")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()

def example_3_error_handling():
    """Example 3: Handling errors and edge cases."""
    print("=" * 60)
    print("Example 3: Error Handling")
    print("=" * 60 + "\n")
    
    # Example 3a: Empty list
    print("3a) Empty product list:")
    try:
        products = extract_products_by_ids([])
        print(f"Found {len(products)} products")
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")
    
    # Example 3b: Invalid input type
    print("\n3b) Invalid input type (string instead of list):")
    try:
        products = extract_products_by_ids("1,2,3")
        print(f"Found {len(products)} products")
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")
    
    # Example 3c: Non-existent IDs
    print("\n3c) Non-existent product IDs:")
    try:
        products = extract_products_by_ids([99999, 88888])
        if products:
            print(f"Found {len(products)} products")
        else:
            print("✓ No products found (as expected for non-existent IDs)")
    except Exception as e:
        print(f"✓ Got result or error: {e}")
    
    print()

def example_4_batch_processing():
    """Example 4: Process multiple products in batch."""
    print("=" * 60)
    print("Example 4: Batch Processing")
    print("=" * 60 + "\n")
    
    try:
        product_ids = [1, 2, 3, 4, 5]
        products = extract_products_by_ids(product_ids)
        
        print(f"Processing {len(products)} products:\n")
        
        for idx, product in enumerate(products, 1):
            # Create slug from product name
            slug = slugify(product['name'])
            filename = f"{product['product_id']}-{slug}.md"
            
            print(f"{idx}. ID: {product['product_id']:>5} | Name: {product['name']:<40} | File: {filename}")
        
        print(f"\n✅ Batch processing completed successfully")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()

def example_5_filter_and_process():
    """Example 5: Filter and process products based on criteria."""
    print("=" * 60)
    print("Example 5: Filter and Process Products")
    print("=" * 60 + "\n")
    
    try:
        # Extract a range of product IDs
        all_ids = range(1, 11)  # IDs from 1 to 10
        
        # Filter: only even IDs
        filtered_ids = [id for id in all_ids if id % 2 == 0]
        
        print(f"Extracting even product IDs: {filtered_ids}\n")
        
        products = extract_products_by_ids(filtered_ids)
        
        print(f"Found {len(products)} products with names containing 'a':")
        for product in products:
            if 'a' in product['name'].lower():
                print(f"  ✓ {product['name']}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()

def main():
    """Run all examples."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "Extract Products by ID Array - Usage Examples".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    try:
        example_1_basic_extraction()
        example_2_process_markdown()
        example_3_error_handling()
        example_4_batch_processing()
        example_5_filter_and_process()
        
        print("=" * 60)
        print("All examples completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

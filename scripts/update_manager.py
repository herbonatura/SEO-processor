#!/usr/bin/env python3
"""
Update manager for updating OpenCart database with optimized product descriptions.
Handles parsing Markdown files and applying changes to the database.
"""

import sys
import re
from pathlib import Path
from dotenv import load_dotenv
import markdown

sys.path.append(str(Path(__file__).parent.parent))

from db_manager import get_db_connection


def extract_field(content, field_name):
    """
    Extract field content from Markdown section.
    Captures everything between ## field_name and the next ## (not ###) section or end of file.
    Properly handles nested ### subsections.
    """
    # Pattern: ## field_name followed by content until next ## at same level (not ###)
    pattern = rf'## {field_name}\n(.*?)(?=\n## [^#]|\n##$|\Z)'
    match = re.search(pattern, content, re.DOTALL)
    if match:
        field_content = match.group(1).strip()
        return field_content
    
    # Debug: Try alternative pattern if first fails
    alt_pattern = rf'## {field_name}\n(.*?)(?=\n##|\Z)'
    alt_match = re.search(alt_pattern, content, re.DOTALL)
    if alt_match:
        content_raw = alt_match.group(1)
        # Remove content that starts with ### (subsections of next ##)
        lines = content_raw.split('\n')
        result_lines = []
        for line in lines:
            if line.startswith('## '):  # Stop if we hit another ## section
                break
            result_lines.append(line)
        field_content = '\n'.join(result_lines).strip()
        return field_content
    
    return ''


def convert_markdown_to_html(text):
    """Convert Markdown text to HTML."""
    if not text:
        return ''

    # Convert Markdown to HTML
    html = markdown.markdown(text, extensions=['extra', 'nl2br'])

    # Remove <br> tags within <ul> and <ol> lists
    html = re.sub(r'(<li>.*?)<br>(.*?</li>)', r'\1\2', html, flags=re.DOTALL)

    # Replace deprecated tags with semantic alternatives
    html = re.sub(r'<b>(.*?)</b>', r'<strong>\1</strong>', html)
    html = re.sub(r'<i>(.*?)</i>', r'<em>\1</em>', html)

    # Remove any remaining <br> tags
    html = re.sub(r'<br\s*/?>', '', html)

    return html


class UpdateManager:
    """Manages product updates to database from Markdown files."""
    
    def __init__(self):
        """Initialize UpdateManager."""
        load_dotenv()
    
    def parse_markdown_file(self, file_path):
        """
        Parse a single product Markdown file and extract product data.
        
        Args:
            file_path: Path to the product .md file
        
        Returns:
            Product dictionary with updated content
        """
        content = Path(file_path).read_text(encoding='utf-8')
        
        product_id_match = re.search(r'\*\*Product ID:\*\* (\d+)', content)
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
            'meta_keyword': extract_field(content, 'Meta Keywords')
        }
        
        return product
    
    def parse_all_markdown_files(self, data_dir):
        """
        Parse all product Markdown files in a directory.
        
        Args:
            data_dir: Path to the directory containing .md files
        
        Returns:
            List of product dictionaries
        """
        products = []
        md_files = sorted(Path(data_dir).glob('*.md'))
        
        for file_path in md_files:
            product = self.parse_markdown_file(file_path)
            if product:
                products.append(product)
        
        return products
    
    def get_dump_processed_dirs(self, products_dir):
        """
        Get list of processed/ directories from all dumps.
        
        Args:
            products_dir: Path to the products directory
        
        Returns:
            List of dump information dictionaries
        """
        dumps = []
        
        for dump_path in sorted(Path(products_dir).glob('dump-*')):
            if not dump_path.is_dir():
                continue
            
            processed_dir = dump_path / 'processed'
            if not processed_dir.exists():
                continue
            
            md_files = sorted(processed_dir.glob('*.md'))
            if md_files:
                product_ids = []
                for md_file in md_files:
                    try:
                        product_id = int(md_file.name.split('-')[0])
                        product_ids.append(product_id)
                    except (ValueError, IndexError):
                        pass
                
                if product_ids:
                    dumps.append({
                        'dump_name': dump_path.name,
                        'processed_dir': processed_dir,
                        'product_ids': sorted(product_ids),
                        'count': len(product_ids)
                    })
        
        return dumps
    
    def get_product_ids_from_dump(self, dump_dir):
        """
        Get list of product IDs available in a dump's processed/ folder.
        
        Args:
            dump_dir: Path to dump directory
        
        Returns:
            List of product IDs, or None if directory doesn't exist
        """
        processed_dir = Path(dump_dir) / 'processed'
        
        if not processed_dir.exists():
            return None
        
        product_ids = []
        md_files = sorted(processed_dir.glob('*.md'))
        
        for md_file in md_files:
            try:
                product_id = int(md_file.name.split('-')[0])
                product_ids.append(product_id)
            except (ValueError, IndexError):
                pass
        
        return sorted(product_ids) if product_ids else []
    
    def update_database(self, products, dry_run=True):
        """
        Update product descriptions in the database.
        
        Args:
            products: List of product dictionaries
            dry_run: If True, only preview changes without applying
        
        Returns:
            Number of products updated
        """
        if not products:
            print("❌ No hay productos para actualizar")
            return 0
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        updated_count = 0
        
        update_query = """
            UPDATE product_description
            SET 
                name = %s,
                summary = %s,
                description = %s,
                meta_title = %s,
                meta_description = %s,
                meta_keyword = %s
            WHERE product_id = %s AND language_id = %s
        """
        
        product_ids = [p['product_id'] for p in products]
        
        if dry_run:
            print(f"\n📋 [PREVIEW] Productos a actualizar ({len(products)} total):")
            print(f"   IDs: {', '.join(map(str, sorted(product_ids)))}")
        
        for product in products:
            description_html = convert_markdown_to_html(product['description'])
            
            values = (
                product['name'],
                product['summary'],
                description_html,
                product['meta_title'],
                product['meta_description'],
                product['meta_keyword'],
                product['product_id'],
                product['language_id']
            )
            
            if not dry_run:
                cursor.execute(update_query, values)
                updated_count += 1
                print(f"✓ Actualizado Producto ID {product['product_id']}")
            else:
                updated_count += 1
        
        if not dry_run:
            conn.commit()
            print(f"\n✅ {updated_count} producto(s) actualizado(s) correctamente")
        else:
            print(f"\n[PREVIEW] Se actualizarían {len(products)} producto(s)")
        
        cursor.close()
        conn.close()
        
        return updated_count
    
    def update_from_dump(self, dump_dir, product_ids=None, dry_run=True):
        """
        Update products from a specific dump's processed/ folder.
        
        Args:
            dump_dir: Path to dump directory
            product_ids: List of specific product IDs to update. If None, updates all products in dump.
            dry_run: If True, only preview changes
        
        Returns:
            Number of products updated
        """
        processed_dir = Path(dump_dir) / 'processed'
        
        if not processed_dir.exists():
            print(f"❌ No existe la carpeta processed/ en {dump_dir}")
            return 0
        
        # Get all available product IDs
        available_ids = self.get_product_ids_from_dump(dump_dir)
        
        if not available_ids:
            print(f"❌ No se encontraron archivos .md en {processed_dir}")
            return 0
        
        # Determine which products to process
        if product_ids:
            # Filter to only valid IDs that exist in the dump
            invalid_ids = [pid for pid in product_ids if pid not in available_ids]
            if invalid_ids:
                print(f"⚠️  IDs no encontrados en el dump: {', '.join(map(str, invalid_ids))}")
            
            valid_product_ids = [pid for pid in product_ids if pid in available_ids]
            if not valid_product_ids:
                print(f"❌ Ninguno de los IDs especificados se encuentran en el dump")
                return 0
        else:
            valid_product_ids = available_ids
        
        # Parse only the requested products
        products = []
        for product_id in sorted(valid_product_ids):
            file_path = processed_dir / f"{product_id}-*.md"
            matching_files = list(processed_dir.glob(f"{product_id}-*.md"))
            
            if matching_files:
                product = self.parse_markdown_file(matching_files[0])
                if product:
                    products.append(product)
        
        if not products:
            print(f"❌ No se pudieron procesar los productos del dump")
            return 0
        
        dump_name = Path(dump_dir).name
        print(f"📁 Dump: {dump_name}")
        print(f"✅ Productos en dump: {len(available_ids)} (IDs: {', '.join(map(str, available_ids))})")
        
        if product_ids:
            print(f"📌 Seleccionados para actualizar: {len(products)} (IDs: {', '.join(map(str, sorted(valid_product_ids)))})\n")
        else:
            print(f"📌 Actualizando todos los productos del dump\n")
        
        return self.update_database(products, dry_run)
    
    def update_single_product(self, file_path, dry_run=True):
        """
        Update a single product from a Markdown file.
        
        Args:
            file_path: Path to the product .md file
            dry_run: If True, only preview changes
        
        Returns:
            1 if updated, 0 otherwise
        """
        product = self.parse_markdown_file(file_path)
        
        if not product:
            print(f"❌ No se pudo parsear el archivo {file_path}")
            return 0
        
        return self.update_database([product], dry_run)

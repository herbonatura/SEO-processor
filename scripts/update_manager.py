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
    """Extract field content from Markdown section."""
    pattern = rf'## {field_name}\n(.*?)(?=\n##|\Z)'
    match = re.search(pattern, content, re.DOTALL)
    return match.group(1).strip() if match else ''


def convert_markdown_to_html(text):
    """Convert Markdown text to HTML."""
    if not text:
        return ''
    return markdown.markdown(text, extensions=['extra', 'nl2br'])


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
                products_info = []
                for md_file in md_files:
                    try:
                        product_id = int(md_file.name.split('-')[0])
                        products_info.append({
                            'id': product_id,
                            'name': md_file.name,
                            'path': md_file
                        })
                    except (ValueError, IndexError):
                        pass
                
                if products_info:
                    dumps.append({
                        'dump_name': dump_path.name,
                        'processed_dir': processed_dir,
                        'products': products_info
                    })
        
        return dumps
    
    def update_database(self, products, dry_run=True):
        """
        Update product descriptions in the database.
        
        Args:
            products: List of product dictionaries
            dry_run: If True, only preview changes without applying
        
        Returns:
            Number of products updated
        """
        conn = get_db_connection()
        cursor = conn.cursor()
        
        updated_count = 0
        
        for product in products:
            description_html = convert_markdown_to_html(product['description'])
            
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
        
        if dry_run:
            print(f"\n[PREVIEW] Producto ID {product['product_id']} (Idioma {product['language_id']}):")
            print(f"  Nombre: {product['name'][:50]}...")
            print(f"  Meta Title: {product['meta_title'][:50]}...")
        else:
            cursor.execute(update_query, values)
            updated_count += 1
            print(f"✓ Actualizado Producto ID {product['product_id']} (Idioma {product['language_id']})")
        
        if not dry_run:
            conn.commit()
            print(f"\n✅ {updated_count} producto(s) actualizado(s) correctamente")
        else:
            print(f"\n[PREVIEW] Se actualizarían {len(products)} producto(s)")
        
        cursor.close()
        conn.close()
        
        return updated_count
    
    def update_from_dump(self, dump_dir, dry_run=True):
        """
        Update products from a specific dump's processed/ folder.
        
        Args:
            dump_dir: Path to dump directory
            dry_run: If True, only preview changes
        
        Returns:
            Number of products updated
        """
        processed_dir = Path(dump_dir) / 'processed'
        
        if not processed_dir.exists():
            print(f"❌ No existe la carpeta processed/ en {dump_dir}")
            return 0
        
        products = self.parse_all_markdown_files(processed_dir)
        
        if not products:
            print(f"❌ No se encontraron archivos .md en {processed_dir}")
            return 0
        
        print(f"✅ Encontrados {len(products)} producto(s) para actualizar")
        print(f"   Desde: {processed_dir}\n")
        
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

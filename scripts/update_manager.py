#!/usr/bin/env python3
"""
Update manager for updating OpenCart database with optimized product descriptions.
Handles parsing Markdown files and applying changes to the database.
"""

import sys
import re
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))

from db_manager import get_db_connection
from markdown_manager import MarkdownManager
from exceptions import MarkdownValidationError
from logger import log


class UpdateManager:
    """Manages product updates to database from Markdown files."""
    
    def __init__(self):
        """Initialize UpdateManager."""
        load_dotenv()
    
    def _log_sql_trace(self, query, values):
        """
        Log SQL query with values for debugging.
        
        Args:
            query: SQL query template with %s placeholders
            values: Tuple of values to be substituted
        """
        # Replace %s with actual values for display (showing first 50 chars of long fields)
        display_values = []
        for value in values:
            if isinstance(value, str):
                if len(value) > 50:
                    display_values.append(f"'{value[:50]}...'")
                else:
                    display_values.append(f"'{value}'")
            else:
                display_values.append(str(value))
        
        # Build display query
        display_query = query
        for value in display_values:
            display_query = display_query.replace('%s', value, 1)
        
        log.plain("\n   SQL TRACE:")
        for line in display_query.split('\n'):
            log.plain(f"   {line}")
        log.plain("")
    
    def parse_markdown_file(self, file_path):
        """
        Parse a single product Markdown file and extract product data.
        
        Includes comprehensive validation:
        - Structure validation (Product ID, Language ID presence)
        - HTML tag detection and reporting
        - Required fields presence and non-empty validation
        - Line-level error reporting
        
        Args:
            file_path: Path to the product .md file
        
        Returns:
            Product dictionary with updated content
        
        Raises:
            MarkdownValidationError: If validation fails with detailed error info
        """
        # Validate file before processing
        MarkdownManager.validate_file(file_path)
        
        # File is valid, now extract content
        content = Path(file_path).read_text(encoding='utf-8')
        
        product_id_match = re.search(r'\*\*Product ID:\*\* (\d+)', content)
        
        if not product_id_match:
            raise MarkdownValidationError(
                "No se encontró el identificador de producto",
                file_path=file_path
            )
        
        product = {
            'product_id': int(product_id_match.group(1)),
            'language_id': 2,  # Always use Spanish (language_id = 2)
            'name': MarkdownManager.extract_field(content, 'Name'),
            'summary': MarkdownManager.extract_field(content, 'Summary'),
            'description': MarkdownManager.extract_field(content, 'Description'),
            'meta_title': MarkdownManager.extract_field(content, 'Meta Title'),
            'meta_description': MarkdownManager.extract_field(content, 'Meta Description'),
            'meta_keyword': MarkdownManager.extract_field(content, 'Meta Keywords')
        }
        
        return product
    
    def parse_all_markdown_files(self, data_dir):
        """
        Parse all product Markdown files in a directory.
        
        Validates each file and reports any errors with file path and line numbers.
        Stops on first error to prevent partial data import.
        
        Args:
            data_dir: Path to the directory containing .md files
        
        Returns:
            List of product dictionaries (all validated)
        
        Raises:
            MarkdownValidationError: On first validation error encountered
        """
        products = []
        md_files = sorted(Path(data_dir).glob('*.md'))
        
        for file_path in md_files:
            try:
                product = self.parse_markdown_file(file_path)
                if product:
                    products.append(product)
            except MarkdownValidationError as e:
                # Re-raise with full context - this halts the import process
                raise e
        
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
            log.error("No hay productos para actualizar")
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
            log.preview(f"Productos a actualizar ({len(products)} total):")
            print(f"   IDs: {', '.join(map(str, sorted(product_ids)))}")
        
        for product in products:
            description_html = MarkdownManager.convert_markdown_to_html(product['description'])
            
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
                # Log SQL trace
                log.item(f"Actualizando Producto ID {product['product_id']}")
                self._log_sql_trace(update_query, values)
                
                cursor.execute(update_query, values)
                updated_count += 1
            else:
                updated_count += 1
        
        if not dry_run:
            conn.commit()
            log.success(f"{updated_count} producto(s) actualizado(s) correctamente")
        else:
            print(f"\n[PREVIEW] Se actualizarían {len(products)} producto(s)")
        
        cursor.close()
        conn.close()
        
        return updated_count
    
    def update_from_dump(self, dump_dir, product_ids=None, dry_run=True):
        """
        Update products from a specific dump's processed/ folder.
        
        Validates all files before processing. On validation error, stops and reports
        with detailed line and product information.
        
        Args:
            dump_dir: Path to dump directory
            product_ids: List of specific product IDs to update. If None, updates all products in dump.
            dry_run: If True, only preview changes
        
        Returns:
            Number of products updated
        
        Raises:
            MarkdownValidationError: On any validation error (with full context)
        """
        processed_dir = Path(dump_dir) / 'processed'
        
        if not processed_dir.exists():
            log.error(f"No existe la carpeta processed/ en {dump_dir}")
            return 0
        
        # Get all available product IDs
        available_ids = self.get_product_ids_from_dump(dump_dir)
        
        if not available_ids:
            log.error(f"No se encontraron archivos .md en {processed_dir}")
            return 0
        
        # Determine which products to process
        if product_ids:
            # Filter to only valid IDs that exist in the dump
            invalid_ids = [pid for pid in product_ids if pid not in available_ids]
            if invalid_ids:
                log.warning(f"IDs no encontrados en el dump: {', '.join(map(str, invalid_ids))}")
            
            valid_product_ids = [pid for pid in product_ids if pid in available_ids]
            if not valid_product_ids:
                log.error("Ninguno de los IDs especificados se encuentran en el dump")
                return 0
        else:
            valid_product_ids = available_ids
        
        # Parse only the requested products with validation
        products = []
        validation_errors = []
        
        for product_id in sorted(valid_product_ids):
            matching_files = list(processed_dir.glob(f"{product_id}-*.md"))
            
            if matching_files:
                try:
                    product = self.parse_markdown_file(matching_files[0])
                    if product:
                        products.append(product)
                except MarkdownValidationError as e:
                    # Collect validation error - don't stop, continue processing
                    validation_errors.append(str(e))
        
        # Report any validation errors
        if validation_errors:
            print("\n" + "="*60)
            log.header("ERRORES DE VALIDACIÓN ENCONTRADOS")
            print("="*60)
            for error_msg in validation_errors:
                print(f"\n{error_msg}")
            print("\n" + "="*60)
            log.error("No se pudieron procesar los productos debido a errores de validación")
            raise MarkdownValidationError(
                "Existen errores de validación en los archivos Markdown. "
                "Por favor, revisa los mensajes arriba y corrige los archivos."
            )
        
        if not products:
            log.error("No se pudieron procesar los productos del dump")
            return 0
        
        dump_name = Path(dump_dir).name
        log.package(f"Dump: {dump_name}")
        log.success(f"Productos en dump: {len(available_ids)} (IDs: {', '.join(map(str, available_ids))})")
        
        if product_ids:
            log.focus(f"Seleccionados para actualizar: {len(products)} (IDs: {', '.join(map(str, sorted(valid_product_ids)))})\n")
        else:
            log.focus(f"Actualizando todos los productos del dump\n")
        
        return self.update_database(products, dry_run)
    
    def update_single_product(self, file_path, dry_run=True):
        """
        Update a single product from a Markdown file.
        
        Validates the file before processing with detailed error reporting.
        
        Args:
            file_path: Path to the product .md file
            dry_run: If True, only preview changes
        
        Returns:
            1 if updated, 0 otherwise
        
        Raises:
            MarkdownValidationError: If validation fails (with full context)
        """
        try:
            product = self.parse_markdown_file(file_path)
        except MarkdownValidationError as e:
            print(e)
            return 0
        
        if not product:
            log.error(f"No se pudo parsear el archivo {file_path}")
            return 0
        
        return self.update_database([product], dry_run)

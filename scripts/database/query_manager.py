
#!/usr/bin/env python3
"""
Query manager for extracting products from OpenCart database.
Handles all extraction operations with different query strategies.
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from scripts.database.db_manager import get_db_connection
from scripts.database.file_manager import FileManager
from scripts.markdown.markdown_manager import MarkdownManager
from scripts.core.log_manager import log
from scripts.core.utils import generate_filename, parse_comma_separated_ids


class QueryManager:
    """Manages product extraction queries from database."""
    
    def __init__(self):
        """Initialize QueryManager."""
        load_dotenv()
        self.file_manager = FileManager(Path(__file__).parent.parent.parent / "data" / "products")
    
    def _query_products(self, query, params=None):
        """
        Execute a product query and return results.
        
        Args:
            query: SQL query string
            params: Query parameters tuple
        
        Returns:
            List of product dictionaries
        """
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return products
    
    def _save_products_to_files(self, products, file_manager):
        """
        Save products to markdown files.
        
        Args:
            products: List of product dictionaries
            file_manager: FileManager instance
        
        Returns:
            Number of files saved
        """
        saved_count = 0
        for product in products:
            # Save original with raw HTML
            markdown_original = MarkdownManager.create_product_markdown(product, convert_html=False)
            filename = generate_filename(product['product_id'], product['name'])
            
            file_manager.save_file(filename, markdown_original, is_markdown=False, to_processed=False)
            
            # Save processed with converted Markdown
            markdown_processed = MarkdownManager.create_product_markdown(product, convert_html=True)
            file_manager.save_file(filename, markdown_processed, is_markdown=False, to_processed=True)
            
            saved_count += 1
            log.item(filename)
        
        return saved_count
    
    def extract_batch(self, limit):
        """
        Extract products by batch limit.
        
        Args:
            limit: Maximum number of products to extract
        """
        try:
            self.file_manager.create_dump(operation="extract_batch", sql_query=None)
            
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
                LIMIT %s
            """
            
            products = self._query_products(query, (limit,))
            
            if not products:
                log.error("No se encontraron productos")
                return
            
            log.success(f"Encontrados {len(products)} producto(s)\n")
            saved_count = self._save_products_to_files(products, self.file_manager)
            
            # log.info("Copiando archivos de original/ a processed/...")
            # copied_count = self.file_manager.copy_original_to_processed()
            # log.item(f"{copied_count} archivos copiados")
            
            self.file_manager.save_info(additional_data={"limit": limit, "status": "success"})
            
            self._print_summary(saved_count)
        
        except Exception as e:
            log.error(f"Error durante la extracción: {e}")
            import traceback
            traceback.print_exc()
    
    def extract_by_ids(self, product_ids):
        """
        Extract products by ID array.
        
        Args:
            product_ids: List of product IDs to extract
        """
        try:
            if not product_ids:
                log.error("No se ingresaron IDs válidos")
                return
            
            log.upload(f"Extrayendo {len(product_ids)} producto(s): {product_ids}...")
            
            self.file_manager.create_dump(operation="extract_by_ids", product_ids=product_ids)
            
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
            
            products = self._query_products(query, product_ids)
            
            if not products:
                log.error(f"No se encontraron productos con los IDs: {product_ids}")
                return
            
            not_found_ids = set(product_ids) - {p['product_id'] for p in products}
            saved_count = self._save_products_to_files(products, self.file_manager)
            
            # log.info("Copiando archivos de original/ a processed/...")
            # copied_count = self.file_manager.copy_original_to_processed()
            # log.item(f"{copied_count} archivos copiados")
            
            info_data = {
                "not_found_ids": sorted(list(not_found_ids)) if not_found_ids else [],
                "status": "success" if not not_found_ids else "partial"
            }
            self.file_manager.save_info(additional_data=info_data)
            
            self._print_summary(saved_count)
            
            if not_found_ids:
                log.warning(f"IDs no encontrados: {sorted(not_found_ids)}")
        
        except Exception as e:
            log.error(f"Error durante la extracción: {e}")
            import traceback
            traceback.print_exc()
    
    def extract_by_id(self, product_id):
        """
        Extract single product by ID.
        
        Args:
            product_id: Product ID to extract
        """
        if not isinstance(product_id, int) or product_id <= 0:
            log.error("Se requiere un ID válido (número > 0)")
            return
        
        self.extract_by_ids([product_id])
    
    def extract_from_file(self, file_path):
        """
        Extract products from IDs in a file.
        
        Args:
            file_path: Path to file containing comma-separated IDs
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            product_ids = parse_comma_separated_ids(content)
            
            if not product_ids:
                log.error("No se encontraron IDs válidos en el archivo")
                return
            
            log.item(f"{len(product_ids)} IDs encontrados en {Path(file_path).name}")
            self.extract_by_ids(product_ids)
            
            # Update metadata with source file info
            self.file_manager.save_info(additional_data={
                "source_file": Path(file_path).name,
                "source_path": str(file_path)
            })
        
        except Exception as e:
            log.error(f"Error durante la extracción: {e}")
            import traceback
            traceback.print_exc()
    
    def _print_summary(self, count):
        """Print extraction summary."""
        dump_dir = self.file_manager.get_dump_dir()
        log.success(f"{count} producto(s) extraído(s)")
        log.folder("Estructura:")
        print(f"   {dump_dir}/")
        print(f"   ├── original/         (respaldo original)")
        print(f"   ├── processed/        (edita aquí con GitHub Copilot)")
        print(f"   └── info.json         (metadatos)")

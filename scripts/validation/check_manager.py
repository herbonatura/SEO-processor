#!/usr/bin/env python3
"""
Check manager for verifying product data integrity in OpenCart database.
Validates that all required SEO fields are properly filled.
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from scripts.database.db_manager import get_db_connection
from scripts.core.log_manager import log


class CheckManager:
    """Manages product data verification in database."""
    
    # Required fields that should never be empty
    REQUIRED_FIELDS = [
        'name',
        'summary',
        'description',
        'meta_title',
        'meta_description',
        'meta_keyword'
    ]
    
    def __init__(self):
        """Initialize CheckManager."""
        load_dotenv()
    
    def _query_products(self, product_ids):
        """
        Fetch product data from database.
        
        Args:
            product_ids: List of product IDs to check
        
        Returns:
            List of product dictionaries
        """
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        placeholders = ','.join(['%s'] * len(product_ids))
        query = f"""
            SELECT 
                product_id,
                language_id,
                name,
                summary,
                description,
                meta_title,
                meta_description,
                meta_keyword
            FROM product_description
            WHERE product_id IN ({placeholders})
            ORDER BY product_id
        """
        
        cursor.execute(query, product_ids)
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return products
    
    def check_product(self, product):
        """
        Check if a product has all required fields filled.
        
        Args:
            product: Product dictionary from database
        
        Returns:
            Dictionary with check results:
            {
                'product_id': int,
                'is_valid': bool,
                'empty_fields': list,
                'missing_count': int
            }
        """
        empty_fields = []
        
        for field in self.REQUIRED_FIELDS:
            value = product.get(field, '')
            # Check if field is None, empty string, or contains only whitespace
            if value is None or (isinstance(value, str) and not value.strip()):
                empty_fields.append(field)
        
        return {
            'product_id': product['product_id'],
            'language_id': product['language_id'],
            'is_valid': len(empty_fields) == 0,
            'empty_fields': empty_fields,
            'missing_count': len(empty_fields)
        }
    
    def check_products(self, product_ids):
        """
        Check multiple products for data integrity.
        
        Args:
            product_ids: List of product IDs to check
        
        Returns:
            Dictionary with results:
            {
                'total': int,
                'valid': int,
                'invalid': int,
                'results': list of check results
            }
        """
        if not product_ids:
            log.error("No se ingresaron IDs válidos")
            return None
        
        try:
            products = self._query_products(product_ids)
            
            if not products:
                log.error(f"No se encontraron productos con los IDs: {product_ids}")
                return None
            
            check_results = []
            for product in products:
                result = self.check_product(product)
                check_results.append(result)
            
            valid_count = sum(1 for r in check_results if r['is_valid'])
            invalid_count = sum(1 for r in check_results if not r['is_valid'])
            
            return {
                'total': len(check_results),
                'valid': valid_count,
                'invalid': invalid_count,
                'results': check_results
            }
        
        except Exception as e:
            log.error(f"Error durante la comprobación: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def find_correction_file(self, product_id):
        """
        Search for a correction file for a product ID in any processed/ folder.
        
        Args:
            product_id: Product ID to search for
        
        Returns:
            Path to the matching file, or None if not found
        """
        products_dir = Path(__file__).parent.parent / "data" / "products"
        
        if not products_dir.exists():
            return None
        
        # Search in all dump directories
        for dump_dir in sorted(products_dir.glob('dump-*')):
            processed_dir = dump_dir / 'processed'
            if not processed_dir.exists():
                continue
            
            # Look for files starting with the product ID
            matching_files = list(processed_dir.glob(f"{product_id}-*.md"))
            if matching_files:
                return matching_files[0]  # Return first match
        
        return None
    
    def print_check_results(self, check_results):
        """
        Print formatted check results.
        
        Args:
            check_results: Results dictionary from check_products()
        """
        if not check_results:
            return
        
        log.separator()
        log.header("RESULTADO DE COMPROBACIÓN")
        log.separator()
        print()
        
        # Summary
        total = check_results['total']
        valid = check_results['valid']
        invalid = check_results['invalid']
        
        print(f"Total de productos: {total}")
        print(f"✅ Válidos: {valid}")
        print(f"❌ Inválidos: {invalid}")
        print()
        
        # Detailed results
        if invalid > 0:
            log.header("PRODUCTOS CON CAMPOS VACÍOS")
            print()
            
            invalid_products = [r for r in check_results['results'] if not r['is_valid']]
            
            for result in invalid_products:
                product_id = result['product_id']
                language_id = result['language_id']
                empty_fields = result['empty_fields']
                missing_count = result['missing_count']
                
                # Check if correction file exists
                correction_file = self.find_correction_file(product_id)
                has_file = "✏️  " if correction_file else "   "
                
                print(f"❌ {has_file}Producto ID: {product_id} (Idioma: {language_id})")
                print(f"   Campos vacíos ({missing_count}/{len(self.REQUIRED_FIELDS)}):")
                for field in empty_fields:
                    print(f"      • {field}")
                if correction_file:
                    print(f"   📝 Fichero disponible: {correction_file.name}")
                print()
        else:
            log.success("✅ Todos los productos tienen los campos correctamente completados\n")
        
        # Valid products if any invalid exist (for reference)
        if invalid > 0 and valid > 0:
            log.header("PRODUCTOS VÁLIDOS")
            print()
            valid_ids = [r['product_id'] for r in check_results['results'] if r['is_valid']]
            print(f"✅ IDs válidos: {', '.join(map(str, valid_ids))}")
            print()

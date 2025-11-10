#!/usr/bin/env python3
"""
SEO-processor: OpenCart 1.5.6 content optimizer using AI.

Main entry point for the application with interactive menu.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))

from extract_products import extract_products, extract_products_by_ids, convert_to_markdown, slugify, get_db_connection
from update_products import parse_all_markdown_files, update_database

def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60 + "\n")

def extract_menu():
    """Extract products menu."""
    print_header("EXTRACCIÓN DE PRODUCTOS")
    
    print("¿Cómo deseas extraer los productos?")
    print("1. Extraer por lotes (cantidad)")
    print("2. Extraer producto específico (por ID)")
    print("3. Extraer múltiples productos (por array de IDs)")
    print("4. Volver al menú principal")
    print()
    
    choice = input("Elige una opción (1-4): ").strip()
    
    if choice == "1":
        try:
            limit = int(input("\n¿Cuántos productos deseas extraer? "))
            if limit <= 0:
                print("❌ La cantidad debe ser mayor a 0")
                return
            
            print(f"\n📥 Extrayendo {limit} producto(s)...")
            extract_products_batch(limit)
        except ValueError:
            print("❌ Por favor ingresa un número válido")
    
    elif choice == "2":
        try:
            product_id = int(input("\n¿Cuál es el ID del producto? "))
            if product_id <= 0:
                print("❌ El ID debe ser mayor a 0")
                return
            
            print(f"\n📥 Extrayendo producto ID {product_id}...")
            extract_products_by_id(product_id)
        except ValueError:
            print("❌ Por favor ingresa un número válido")
    
    elif choice == "3":
        extract_products_by_ids_array()
    
    elif choice == "4":
        return
    
    else:
        print("❌ Opción no válida")

def extract_products_batch(limit):
    """Extract multiple products."""
    try:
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
            LIMIT %s
        """
        
        cursor.execute(query, (limit,))
        products = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        if not products:
            print("❌ No se encontraron productos")
            return
        
        # Create output directory
        output_dir = Path(__file__).parent / "scripts" / "data" / "products"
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
        
        print(f"\n✅ {saved_count} producto(s) extraído(s) en: {output_dir}")
    
    except Exception as e:
        print(f"❌ Error durante la extracción: {e}")

def extract_products_by_id(product_id):
    """Extract a single product by ID."""
    try:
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
            WHERE pd.product_id = %s
        """
        
        cursor.execute(query, (product_id,))
        product = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not product:
            print(f"❌ No se encontró producto con ID {product_id}")
            return
        
        # Create output directory
        output_dir = Path(__file__).parent / "scripts" / "data" / "products"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        markdown_content = convert_to_markdown(product)
        
        filename_base = slugify(product['name'] or f"product-{product['product_id']}")
        filename = f"{product['product_id']}-{filename_base}.md"
        
        output_path = output_dir / filename
        output_path.write_text(markdown_content, encoding='utf-8')
        
        print(f"  ✓ {filename}")
        print(f"\n✅ Producto extraído en: {output_dir}")
    
    except Exception as e:
        print(f"❌ Error durante la extracción: {e}")

def extract_products_by_ids_array():
    """Extract multiple products by ID array."""
    try:
        ids_input = input("\n¿Ingresa los IDs separados por comas (ej: 1,2,3,5): ").strip()
        
        if not ids_input:
            print("❌ No ingresaste ningún ID")
            return
        
        # Parse IDs from comma-separated string
        try:
            product_ids = [int(id_str.strip()) for id_str in ids_input.split(',')]
            # Remove duplicates and sort
            product_ids = sorted(set(product_ids))
        except ValueError:
            print("❌ Por favor ingresa solo números separados por comas")
            return
        
        if not product_ids:
            print("❌ No se ingresaron IDs válidos")
            return
        
        print(f"\n📥 Extrayendo {len(product_ids)} producto(s): {product_ids}...")
        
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
        
        if not products:
            print(f"❌ No se encontraron productos con los IDs: {product_ids}")
            return
        
        # Create output directory
        output_dir = Path(__file__).parent / "scripts" / "data" / "products"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        saved_count = 0
        not_found_ids = set(product_ids) - {p['product_id'] for p in products}
        
        for product in products:
            markdown_content = convert_to_markdown(product)
            
            filename_base = slugify(product['name'] or f"product-{product['product_id']}")
            filename = f"{product['product_id']}-{filename_base}.md"
            
            output_path = output_dir / filename
            output_path.write_text(markdown_content, encoding='utf-8')
            saved_count += 1
            print(f"  ✓ {filename}")
        
        print(f"\n✅ {saved_count} producto(s) extraído(s) en: {output_dir}")
        
        if not_found_ids:
            print(f"⚠️  IDs no encontrados en la base de datos: {sorted(not_found_ids)}")
    
    except Exception as e:
        print(f"❌ Error durante la extracción: {e}")

def update_menu():
    """Update products menu."""
    print_header("ACTUALIZACIÓN DE PRODUCTOS")
    
    print("¿Cómo deseas actualizar los productos?")
    print("1. Actualizar todos los archivos en scripts/data/products/ (modo prueba)")
    print("2. Actualizar todos los archivos en scripts/data/products/ (APLICAR cambios)")
    print("3. Actualizar producto específico (modo prueba)")
    print("4. Actualizar producto específico (APLICAR cambios)")
    print("5. Volver al menú principal")
    print()
    
    choice = input("Elige una opción (1-5): ").strip()
    
    if choice == "1":
        print("\n🔍 Modo prueba: Previsualizar cambios (sin aplicar)")
        update_products_batch(dry_run=True)
    
    elif choice == "2":
        confirm = input("\n⚠️  ADVERTENCIA: Esto aplicará cambios a la base de datos. ¿Estás seguro? (s/n): ").strip().lower()
        if confirm == "s":
            print("\n✏️  APLICANDO cambios a la base de datos...")
            update_products_batch(dry_run=False)
        else:
            print("❌ Operación cancelada")
    
    elif choice == "3":
        try:
            product_id = int(input("\n¿Cuál es el ID del producto? "))
            print("\n🔍 Modo prueba: Previsualizar cambios (sin aplicar)")
            update_products_by_id(product_id, dry_run=True)
        except ValueError:
            print("❌ Por favor ingresa un número válido")
    
    elif choice == "4":
        try:
            product_id = int(input("\n¿Cuál es el ID del producto? "))
            confirm = input("\n⚠️  ADVERTENCIA: Esto aplicará cambios a la base de datos. ¿Estás seguro? (s/n): ").strip().lower()
            if confirm == "s":
                print("\n✏️  APLICANDO cambios a la base de datos...")
                update_products_by_id(product_id, dry_run=False)
            else:
                print("❌ Operación cancelada")
        except ValueError:
            print("❌ Por favor ingresa un número válido")
    
    elif choice == "5":
        return
    
    else:
        print("❌ Opción no válida")

def update_products_batch(dry_run=True):
    """Update all products from Markdown files."""
    try:
        data_dir = Path(__file__).parent / "scripts" / "data" / "products"
        
        if not data_dir.exists():
            print(f"❌ Directorio no encontrado: {data_dir}")
            return
        
        md_files = list(data_dir.glob('*.md'))
        
        if not md_files:
            print(f"❌ No se encontraron archivos .md en: {data_dir}")
            return
        
        print(f"📄 Se encontraron {len(md_files)} archivo(s)")
        
        products = parse_all_markdown_files(data_dir)
        
        if not products:
            print("❌ No se pudieron parsear los productos")
            return
        
        print(f"✅ Se parsearon {len(products)} producto(s)")
        
        if dry_run:
            print("\n" + "=" * 60)
            print("PREVISUALIZACIÓN DE CAMBIOS (Modo prueba)")
            print("=" * 60)
            for product in products:
                print(f"\nProducto ID {product['product_id']}:")
                print(f"  Name: {product['name'][:50]}...")
                print(f"  Summary: {product['summary'][:50]}...")
                print(f"  Meta Title: {product['meta_title'][:50]}...")
        else:
            update_database(products, dry_run=False)
            print("\n✅ Productos actualizados en la base de datos")
    
    except Exception as e:
        print(f"❌ Error durante la actualización: {e}")

def update_products_by_id(product_id, dry_run=True):
    """Update a specific product from Markdown file."""
    try:
        data_dir = Path(__file__).parent / "scripts" / "data" / "products"
        
        # Find file starting with product_id
        md_files = list(data_dir.glob(f'{product_id}-*.md'))
        
        if not md_files:
            print(f"❌ No se encontró archivo para producto ID {product_id}")
            return
        
        product_file = md_files[0]
        print(f"📄 Archivo encontrado: {product_file.name}")
        
        from update_products import parse_markdown_file
        product = parse_markdown_file(product_file)
        
        if not product:
            print("❌ No se pudo parsear el producto")
            return
        
        if dry_run:
            print("\n" + "=" * 60)
            print("PREVISUALIZACIÓN DE CAMBIOS (Modo prueba)")
            print("=" * 60)
            print(f"\nProducto ID {product['product_id']}:")
            print(f"  Name: {product['name']}")
            print(f"  Summary: {product['summary'][:80]}...")
            print(f"  Meta Title: {product['meta_title']}")
            print(f"  Meta Description: {product['meta_description']}")
        else:
            update_database([product], dry_run=False)
            print(f"\n✅ Producto ID {product_id} actualizado en la base de datos")
    
    except Exception as e:
        print(f"❌ Error durante la actualización: {e}")

def main():
    """Main application entry point."""
    # Load environment variables
    load_dotenv()
    
    print_header("SEO-processor - Optimizador de contenido OpenCart 1.5.6")
    print("Utiliza GitHub Copilot para optimizar descripciones de productos")
    
    while True:
        print("\n" + "=" * 60)
        print("  MENÚ PRINCIPAL")
        print("=" * 60 + "\n")
        
        print("Selecciona una operación:")
        print("1. Extraer productos")
        print("2. Actualizar productos desde Markdown")
        print("3. Salir")
        print()
        
        choice = input("Elige una opción (1-3): ").strip()
        
        if choice == "1":
            extract_menu()
        elif choice == "2":
            update_menu()
        elif choice == "3":
            print("\n👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción no válida, intenta de nuevo")

if __name__ == "__main__":
    main()

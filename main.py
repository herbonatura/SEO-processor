#!/usr/bin/env python3
"""
SEO-processor: OpenCart 1.5.6 content optimizer using AI.

Main entry point for the application with interactive menu.
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))

from query_manager import QueryManager
from update_manager import UpdateManager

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
    print("4. Extraer desde fichero de IDs")
    print("5. Volver al menú principal")
    print()
    
    choice = input("Elige una opción (1-5): ").strip()
    
    query_manager = QueryManager()
    
    if choice == "1":
        try:
            limit = int(input("\n¿Cuántos productos deseas extraer? "))
            if limit <= 0:
                print("❌ La cantidad debe ser mayor a 0")
                return
            
            query_manager.extract_batch(limit)
        except ValueError:
            print("❌ Por favor ingresa un número válido")
    
    elif choice == "2":
        try:
            product_id = int(input("\n¿Cuál es el ID del producto? "))
            if product_id <= 0:
                print("❌ El ID debe ser mayor a 0")
                return
            
            query_manager.extract_by_id(product_id)
        except ValueError:
            print("❌ Por favor ingresa un número válido")
    
    elif choice == "3":
        print("\n📝 Ingresa los IDs de los productos separados por comas")
        print("   Ejemplo: 1,2,5,10,15")
        ids_input = input("\nIDs a extraer: ").strip()
        
        if not ids_input:
            print("❌ No se ingresó ningún ID")
            return
        
        product_ids = []
        for id_str in ids_input.split(','):
            id_str = id_str.strip()
            if id_str and id_str.isdigit():
                product_ids.append(int(id_str))
        
        product_ids = sorted(set(product_ids))
        
        if not product_ids:
            print("❌ No se encontraron IDs válidos")
            return
        
        query_manager.extract_by_ids(product_ids)
    
    elif choice == "4":
        import_dir = Path(__file__).parent / "data" / "import"
        
        if not import_dir.exists():
            print("❌ No existe la carpeta data/import/")
            return
        
        txt_files = sorted(import_dir.glob("*.txt"))
        
        if not txt_files:
            print("❌ No se encontraron archivos .txt en data/import/")
            return
        
        print("\n📂 Archivos de importación disponibles:")
        for i, file in enumerate(txt_files, 1):
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    id_count = len([id for id in content.split(',') if id.strip() and id.strip().isdigit()])
                print(f"   {i}. {file.name} ({id_count} IDs)")
            except:
                print(f"   {i}. {file.name}")
        
        try:
            choice = input(f"\nSelecciona archivo (1-{len(txt_files)}): ").strip()
            idx = int(choice) - 1
            if idx < 0 or idx >= len(txt_files):
                print("❌ Selección inválida")
                return
            selected_file = txt_files[idx]
        except ValueError:
            print("❌ Debes ingresar un número válido")
            return
        
        query_manager.extract_from_file(selected_file)
    
    elif choice == "5":
        return
    
    else:
        print("❌ Opción no válida")

def update_menu():
    """Update products menu."""
    print_header("ACTUALIZACIÓN DE PRODUCTOS")
    
    print("¿Cómo deseas actualizar los productos?")
    print("1. Actualizar desde dump (modo vista previa)")
    print("2. Actualizar desde dump (APLICAR cambios)")
    print("3. Volver al menú principal")
    print()
    
    choice = input("Elige una opción (1-3): ").strip()
    
    update_manager = UpdateManager()
    products_dir = Path(__file__).parent / "data" / "products"
    
    if choice in ["1", "2"]:
        dry_run = (choice == "1")
        
        if not products_dir.exists():
            print(f"❌ Directorio no encontrado: {products_dir}")
            return
        
        dumps = update_manager.get_dump_processed_dirs(products_dir)
        
        if not dumps:
            print("❌ No se encontraron dumps con archivos procesados")
            print("💡 Ejecuta primero alguna opción de extracción")
            return
        
        # Seleccionar dump
        if len(dumps) > 1:
            print("\n📦 Dumps disponibles con archivos procesados:\n")
            for idx, dump in enumerate(dumps, 1):
                print(f"{idx}. {dump['dump_name']}")
                print(f"   Productos: {dump['count']} - IDs: {', '.join(map(str, dump['product_ids']))}")
            
            try:
                selection = input(f"\nSelecciona dump (1-{len(dumps)}): ").strip()
                dump_idx = int(selection) - 1
                if dump_idx < 0 or dump_idx >= len(dumps):
                    print("❌ Selección inválida")
                    return
                selected_dump = dumps[dump_idx]
            except ValueError:
                print("❌ Debes ingresar un número válido")
                return
        else:
            selected_dump = dumps[0]
            print(f"\n📦 Usando dump: {selected_dump['dump_name']}\n")
        
        # Seleccionar si actualizar todo o productos específicos
        print(f"\n¿Qué deseas hacer?")
        print(f"1. Actualizar TODOS los productos del dump ({selected_dump['count']} total)")
        print(f"2. Actualizar productos específicos (seleccionar por ID)")
        print(f"3. Cancelar")
        
        scope_choice = input("\nElige una opción (1-3): ").strip()
        
        selected_product_ids = None
        
        if scope_choice == "1":
            selected_product_ids = None  # None means all products
        elif scope_choice == "2":
            print(f"\n📝 IDs disponibles en este dump: {', '.join(map(str, selected_dump['product_ids']))}")
            print("   Ingresa los IDs separados por comas")
            print("   Ejemplo: 58,62,64")
            ids_input = input("\nIDs a actualizar: ").strip()
            
            if not ids_input:
                print("❌ No se ingresó ningún ID")
                return
            
            selected_product_ids = []
            for id_str in ids_input.split(','):
                id_str = id_str.strip()
                if id_str and id_str.isdigit():
                    selected_product_ids.append(int(id_str))
            
            if not selected_product_ids:
                print("❌ No se encontraron IDs válidos")
                return
        else:
            print("❌ Operación cancelada")
            return
        
        if dry_run:
            print("\n🔍 MODO VISTA PREVIA - Sin modificar la base de datos\n")
        else:
            print("\n⚠️  MODO APLICAR CAMBIOS - Se modificará la base de datos\n")
            confirm = input("¿Estás seguro? (escribe 'si' para confirmar): ").strip().lower()
            if confirm != 'si':
                print("❌ Operación cancelada")
                return
            print()
        
        dump_path = selected_dump['processed_dir'].parent
        update_manager.update_from_dump(dump_path, product_ids=selected_product_ids, dry_run=dry_run)
    
    elif choice == "3":
        return
    
    else:
        print("❌ Opción no válida")

def main():
    """Main application entry point."""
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

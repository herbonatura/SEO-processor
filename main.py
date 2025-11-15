#!/usr/bin/env python3
"""
SEO-processor: OpenCart 1.5.6 content optimizer using AI.
Main entry point for the application with interactive menu.
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent / 'scripts'))

from query_manager import QueryManager
from update_manager import UpdateManager
from logger import log
from utils import parse_comma_separated_ids


def extract_menu():
    """Extract products menu."""
    log.header_section("EXTRACCIÓN DE PRODUCTOS")
    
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
                log.error("La cantidad debe ser mayor a 0")
                return
            query_manager.extract_batch(limit)
        except ValueError:
            log.error("Por favor ingresa un número válido")
        except Exception as e:
            log.error(f"Error en la operación: {str(e)}")
            log.hint("Por favor, intenta de nuevo")
            input("\nPresiona Enter para volver al menú principal...")
    
    elif choice == "2":
        try:
            product_id = int(input("\n¿Cuál es el ID del producto? "))
            if product_id <= 0:
                log.error("El ID debe ser mayor a 0")
                return
            query_manager.extract_by_id(product_id)
        except ValueError:
            log.error("Por favor ingresa un número válido")
        except Exception as e:
            log.error(f"Error en la operación: {str(e)}")
            log.hint("Por favor, intenta de nuevo")
            input("\nPresiona Enter para volver al menú principal...")
    
    elif choice == "3":
        log.file("Ingresa los IDs de los productos separados por comas")
        print("   Ejemplo: 1,2,5,10,15")
        ids_input = input("\nIDs a extraer: ").strip()
        
        if not ids_input:
            log.error("No se ingresó ningún ID")
            return
        
        try:
            product_ids = parse_comma_separated_ids(ids_input)
            if not product_ids:
                log.error("No se encontraron IDs válidos")
                return
            query_manager.extract_by_ids(product_ids)
        except Exception as e:
            log.error(f"Error en la operación: {str(e)}")
            log.hint("Por favor, intenta de nuevo")
            input("\nPresiona Enter para volver al menú principal...")
    
    elif choice == "4":
        import_dir = Path(__file__).parent / "data" / "import"
        if not import_dir.exists():
            log.error("No existe la carpeta data/import/")
            return
        
        txt_files = sorted(import_dir.glob("*.txt"))
        if not txt_files:
            log.error("No se encontraron archivos .txt en data/import/")
            return
        
        log.folder("Archivos de importación disponibles:")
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
                log.error("Selección inválida")
                return
            selected_file = txt_files[idx]
            query_manager.extract_from_file(selected_file)
        except ValueError:
            log.error("Debes ingresar un número válido")
        except Exception as e:
            log.error(f"Error en la operación: {str(e)}")
            log.hint("Por favor, intenta de nuevo")
            input("\nPresiona Enter para volver al menú principal...")
    
    elif choice == "5":
        return
    else:
        log.error("Opción no válida")


def update_menu():
    """Update products menu."""
    log.header_section("ACTUALIZACIÓN DE PRODUCTOS")
    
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
            log.error(f"Directorio no encontrado: {products_dir}")
            return
        
        dumps = update_manager.get_dump_processed_dirs(products_dir)
        if not dumps:
            log.error("No se encontraron dumps con archivos procesados")
            log.hint("Ejecuta primero alguna opción de extracción")
            return
        
        if len(dumps) > 1:
            log.package("Dumps disponibles con archivos procesados:\n")
            for idx, dump in enumerate(dumps, 1):
                print(f"{idx}. {dump['dump_name']}")
                print(f"   Productos: {dump['count']} - IDs: {', '.join(map(str, dump['product_ids']))}")
            
            try:
                selection = input(f"\nSelecciona dump (1-{len(dumps)}): ").strip()
                dump_idx = int(selection) - 1
                if dump_idx < 0 or dump_idx >= len(dumps):
                    log.error("Selección inválida")
                    return
                selected_dump = dumps[dump_idx]
            except ValueError:
                log.error("Debes ingresar un número válido")
                return
        else:
            selected_dump = dumps[0]
            log.package(f"Usando dump: {selected_dump['dump_name']}\n")
        
        print(f"\n¿Qué deseas hacer?")
        print(f"1. Actualizar TODOS los productos del dump ({selected_dump['count']} total)")
        print(f"2. Actualizar productos específicos (seleccionar por ID)")
        print(f"3. Cancelar")
        
        scope_choice = input("\nElige una opción (1-3): ").strip()
        selected_product_ids = None
        
        if scope_choice == "1":
            selected_product_ids = None
        elif scope_choice == "2":
            log.file(f"IDs disponibles en este dump: {', '.join(map(str, selected_dump['product_ids']))}")
            print("   Ingresa los IDs separados por comas")
            print("   Ejemplo: 58,62,64")
            ids_input = input("\nIDs a actualizar: ").strip()
            
            if not ids_input:
                log.error("No se ingresó ningún ID")
                return
            
            selected_product_ids = parse_comma_separated_ids(ids_input)
            if not selected_product_ids:
                log.error("No se encontraron IDs válidos")
                return
        else:
            log.error("Operación cancelada")
            return
        
        if dry_run:
            log.preview("MODO VISTA PREVIA - Sin modificar la base de datos\n")
        else:
            log.warning("MODO APLICAR CAMBIOS - Se modificará la base de datos\n")
            confirm = input("¿Estás seguro? (escribe 'si' para confirmar): ").strip().lower()
            if confirm != 'si':
                log.error("Operación cancelada")
                return
            print()
        
        try:
            dump_path = selected_dump['processed_dir'].parent
            update_manager.update_from_dump(dump_path, product_ids=selected_product_ids, dry_run=dry_run)
        except Exception as e:
            log.error(f"Error en la operación: {str(e)}")
            log.hint("Por favor, revisa los archivos Markdown y vuelve a intentar")
            input("\nPresiona Enter para volver al menú principal...")
            return
    
    elif choice == "3":
        return
    else:
        log.error("Opción no válida")


def main():
    """Main application entry point."""
    load_dotenv()
    
    log.header_section("SEO-processor - Optimizador de contenido OpenCart 1.5.6")
    print("Utiliza GitHub Copilot para optimizar descripciones de productos")
    
    while True:
        log.separator()
        print("  MENÚ PRINCIPAL")
        log.separator()
        print()
        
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
            log.goodbye("¡Hasta luego!")
            break
        else:
            log.error("Opción no válida, intenta de nuevo")


if __name__ == "__main__":
    main()

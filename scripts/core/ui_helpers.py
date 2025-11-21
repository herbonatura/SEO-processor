#!/usr/bin/env python3
"""
UI Helper functions for common interactive patterns.
Consolidates duplicated UI code across main.py into reusable functions.

Provides helpers for:
- Dump selection with detailed information
- Product scope selection (all vs specific)
- Error handling with consistent messaging
- Validated numeric input
"""

from scripts.core.log_manager import log
from scripts.core.utils import parse_comma_separated_ids


def select_dump_interactive(update_manager, products_dir):
    """
    Interactive dump selection with available dumps listing.
    
    Consolidates duplicated logic from check_menu() and update_menu().
    
    Args:
        update_manager: UpdateManager instance (has get_dump_processed_dirs method)
        products_dir: Path to products directory
    
    Returns:
        Selected dump dict with keys: dump_name, count, product_ids
        OR None if cancelled/error
    """
    dumps = update_manager.get_dump_processed_dirs(products_dir)
    
    if not dumps:
        log.error("No se encontraron dumps con archivos procesados")
        log.hint("Ejecuta primero una extracción (opción 1 en el menú de extracción)")
        return None
    
    # If only one dump, select it automatically
    if len(dumps) == 1:
        selected_dump = dumps[0]
        log.package(f"Usando dump: {selected_dump['dump_name']}\n")
        return selected_dump
    
    # Multiple dumps: ask user to select
    log.package("Dumps disponibles con archivos procesados:\n")
    for idx, dump in enumerate(dumps, 1):
        print(f"{idx}. {dump['dump_name']}")
        print(f"   Productos: {dump['count']} - IDs: {', '.join(map(str, dump['product_ids']))}")
    
    try:
        selection = input(f"\nSelecciona dump (1-{len(dumps)}): ").strip()
        dump_idx = int(selection) - 1
        
        if dump_idx < 0 or dump_idx >= len(dumps):
            log.error("Selección inválida")
            return None
        
        selected_dump = dumps[dump_idx]
        return selected_dump
        
    except ValueError:
        log.error("Debes ingresar un número válido")
        return None


def select_products_scope_interactive(selected_dump):
    """
    Interactive product scope selection (all vs specific).
    
    Consolidates duplicated logic from check_menu() and update_menu().
    
    Args:
        selected_dump: Selected dump dict with product_ids
    
    Returns:
        Tuple (scope_mode, product_ids)
        - scope_mode: 'all' or 'specific'
        - product_ids: None if 'all', list of IDs if 'specific'
        
        OR (None, None) if cancelled/error
    """
    print(f"\n1. Comprobar TODOS los productos del dump ({selected_dump['count']} total)")
    print(f"2. Comprobar productos específicos (seleccionar por ID)")
    print(f"3. Cancelar")
    
    scope_choice = input("\nElige una opción (1-3): ").strip()
    
    if scope_choice == "1":
        return ("all", None)
    
    elif scope_choice == "2":
        log.file(f"IDs disponibles en este dump: {', '.join(map(str, selected_dump['product_ids']))}")
        print("   Ingresa los IDs separados por comas")
        print("   Ejemplo: 58,62,64")
        
        ids_input = input("\nIDs a comprobar: ").strip()
        
        if not ids_input:
            log.error("No se ingresó ningún ID")
            return (None, None)
        
        selected_product_ids = parse_comma_separated_ids(ids_input)
        
        if not selected_product_ids:
            log.error("No se encontraron IDs válidos")
            return (None, None)
        
        return ("specific", selected_product_ids)
    
    else:
        log.error("Operación cancelada")
        return (None, None)


def handle_operation_error(exception, operation_name="la operación"):
    """
    Centralized error handling with consistent messaging.
    
    Consolidates duplicated error handling blocks.
    
    Args:
        exception: Exception object to handle
        operation_name: Name of operation that failed (for user message)
    """
    log.error(f"Error en {operation_name}: {str(exception)}")
    log.hint("Por favor, intenta de nuevo")
    input("\nPresiona Enter para volver al menú principal...")


def input_positive_integer(prompt, max_value=None):
    """
    Get validated positive integer input from user.
    
    Consolidates duplicated numeric input validation.
    
    Args:
        prompt: User prompt message
        max_value: Optional maximum value (inclusive)
    
    Returns:
        Positive integer, or None if validation fails
    """
    try:
        value = int(input(prompt).strip())
        
        if value <= 0:
            log.error("El valor debe ser mayor a 0")
            return None
        
        if max_value is not None and value > max_value:
            log.error(f"El valor debe ser menor o igual a {max_value}")
            return None
        
        return value
        
    except ValueError:
        log.error("Por favor ingresa un número válido")
        return None


def input_comma_separated_ids(prompt, available_ids=None):
    """
    Get validated comma-separated ID input from user.
    
    Args:
        prompt: User prompt message
        available_ids: Optional list of valid IDs (for validation)
    
    Returns:
        List of integers, or None if validation fails
    """
    ids_input = input(prompt).strip()
    
    if not ids_input:
        log.error("No se ingresó ningún ID")
        return None
    
    product_ids = parse_comma_separated_ids(ids_input)
    
    if not product_ids:
        log.error("No se encontraron IDs válidos")
        return None
    
    if available_ids is not None:
        invalid_ids = [pid for pid in product_ids if pid not in available_ids]
        if invalid_ids:
            log.error(f"IDs no encontrados en el dump: {', '.join(map(str, invalid_ids))}")
            return None
    
    return product_ids

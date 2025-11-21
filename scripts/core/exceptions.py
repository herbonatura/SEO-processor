#!/usr/bin/env python3
"""
Centralized exceptions for SEO-processor.
Provides consistent error handling across the application.
"""

from .log_manager import log


class SEOProcessorException(Exception):
    """Base exception for SEO-processor."""
    
    def __init__(self, message):
        """Initialize exception."""
        self.message = message
        super().__init__(message)


class MarkdownValidationError(SEOProcessorException):
    """Exception raised when Markdown validation fails."""
    
    def __init__(self, message, file_path=None, line_number=None, product_id=None):
        """
        Initialize validation error with context.
        
        Args:
            message: Error description
            file_path: Path to the markdown file
            line_number: Line number where error occurred
            product_id: Product ID being validated
        """
        self.message = message
        self.file_path = file_path
        self.line_number = line_number
        self.product_id = product_id
        
        # Build detailed error message
        error_parts = [f"{log.ERROR} Error de validación Markdown: {message}"]
        
        if product_id:
            error_parts.append(f"   Producto ID: {product_id}")
        
        if file_path:
            error_parts.append(f"   Archivo: {file_path}")
        
        if line_number:
            error_parts.append(f"   Línea: {line_number}")
        
        full_message = "\n".join(error_parts)
        super().__init__(full_message)


class DatabaseError(SEOProcessorException):
    """Exception raised when database operations fail."""
    
    def __init__(self, message, query=None):
        """
        Initialize database error.
        
        Args:
            message: Error description
            query: The query that failed (optional)
        """
        self.message = message
        self.query = query
        super().__init__(message)


class FileOperationError(SEOProcessorException):
    """Exception raised when file operations fail."""
    pass


class InvalidInputError(SEOProcessorException):
    """Exception raised when user input is invalid."""
    pass

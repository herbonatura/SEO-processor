"""
Core utilities and infrastructure for SEO-processor.
Contains logging, exceptions, and shared utilities.
"""

from .log_manager import log
from .exceptions import (
    SEOProcessorException,
    MarkdownValidationError,
    DatabaseError,
    FileOperationError,
    InvalidInputError
)
from .utils import (
    slugify,
    generate_filename,
    parse_product_id_from_filename,
    parse_comma_separated_ids,
    clean_plain_text
)

__all__ = [
    'log',
    'SEOProcessorException',
    'MarkdownValidationError',
    'DatabaseError',
    'FileOperationError',
    'InvalidInputError',
    'slugify',
    'generate_filename',
    'parse_product_id_from_filename',
    'parse_comma_separated_ids',
    'clean_plain_text'
]

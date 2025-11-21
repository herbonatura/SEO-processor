#!/usr/bin/env python3
"""
Shared utility functions for SEO-processor.
Centralizes common operations (slugify, string processing, etc).
"""

import re
import unicodedata


def slugify(text):
    """
    Convert text to URL-friendly slug.
    
    Removes special characters, converts to lowercase, and normalizes spacing.
    
    Args:
        text: Text to slugify
    
    Returns:
        URL-friendly slug (max 100 characters)
    """
    if not text:
        return "unnamed"
    
    # Normalize Unicode characters
    text = unicodedata.normalize('NFKD', text)
    # Remove non-ASCII characters
    text = text.encode('ascii', 'ignore').decode('ascii')
    # Convert to lowercase
    text = text.lower()
    # Replace non-alphanumeric characters with hyphens
    text = re.sub(r'[^a-z0-9]+', '-', text)
    # Remove multiple consecutive hyphens
    text = re.sub(r'-+', '-', text)
    # Remove leading/trailing hyphens and truncate
    return text.strip('-')[:100]


def generate_filename(product_id, product_name):
    """
    Generate a markdown filename for a product.
    
    Format: {product_id}-{slugified_name}.md
    
    Args:
        product_id: Product ID
        product_name: Product name
    
    Returns:
        Filename string
    """
    slug = slugify(product_name or f"product-{product_id}")
    return f"{product_id}-{slug}.md"


def parse_product_id_from_filename(filename):
    """
    Extract product ID from filename.
    
    Expected format: {product_id}-{slug}.md
    
    Args:
        filename: Filename string
    
    Returns:
        Product ID as integer, or None if parsing fails
    """
    try:
        product_id = int(filename.split('-')[0])
        return product_id
    except (ValueError, IndexError):
        return None


def parse_comma_separated_ids(input_string):
    """
    Parse comma-separated product IDs from user input.
    
    Handles whitespace, duplicates, and invalid entries.
    
    Args:
        input_string: Comma-separated ID string (e.g., "1,2,5")
    
    Returns:
        Sorted list of unique valid product IDs
    """
    product_ids = []
    
    for id_str in input_string.split(','):
        id_str = id_str.strip()
        if id_str and id_str.isdigit():
            product_ids.append(int(id_str))
    
    # Return sorted unique IDs
    return sorted(set(product_ids))


def clean_plain_text(text):
    """
    Remove all Markdown formatting from text for plain text fields.
    
    Removes:
    - Bold markers: **text** → text
    - Italic markers: *text* → text, _text_ → text
    - Code markers: `code` → code
    - Links: [text](url) → text
    - Headers: # Title → Title
    - Lists: - item → item
    - HTML entities and tags
    
    Used for fields that should be pure plain text (e.g., Summary).
    
    Args:
        text: Text potentially containing Markdown formatting
    
    Returns:
        Plain text without Markdown formatting
    """
    if not text:
        return text
    
    # Remove bold markers: **text** → text
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    
    # Remove italic markers: *text* → text, _text_ → text
    text = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'\1', text)
    text = re.sub(r'_(.+?)_', r'\1', text)
    
    # Remove code markers: `code` → code
    text = re.sub(r'`(.+?)`', r'\1', text)
    
    # Remove markdown links: [text](url) → text
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)
    
    # Remove headers: # Title → Title
    text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
    
    # Remove list markers: - item, * item, + item → item
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    
    # Remove HTML entities and tags
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'&[a-z]+;', '', text, flags=re.IGNORECASE)
    
    # Clean up excessive whitespace
    text = re.sub(r'\n\s*\n', '\n', text)  # Remove blank lines
    text = re.sub(r'\s+', ' ', text)  # Collapse multiple spaces
    
    return text.strip()

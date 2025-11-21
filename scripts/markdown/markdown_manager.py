#!/usr/bin/env python3
"""
Markdown manager for product descriptions.
Provides validation, parsing, conversion, and field extraction utilities.
Centralizes all markdown-related operations for consistency across the application.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import re
import markdown as md_lib

from scripts.core.exceptions import MarkdownValidationError


class MarkdownManager:
    """Centralized markdown operations for extraction, validation, and conversion."""
    
    # Patterns for validation
    PRODUCT_ID_PATTERN = r'\*\*Product ID:\*\* (\d+)'
    HTML_TAG_PATTERN = r'<(?!--)[^>]+>'  # Matches HTML tags but not HTML comments
    
    REQUIRED_FIELDS = ['Name', 'Summary', 'Description', 'Meta Title', 'Meta Description', 'Meta Keywords']
    
    # ==================== FIELD EXTRACTION ====================
    
    @staticmethod
    def extract_field(content, field_name):
        """
        Extract field content from Markdown section.
        Captures everything between ## field_name and the next ## (not ###) section or end of file.
        Properly handles nested ### subsections.
        
        Args:
            content: Full markdown content
            field_name: Name of the field to extract (e.g., 'Name', 'Description')
        
        Returns:
            String with field content (empty string if not found)
        """
        # Split content by lines for robust parsing
        lines = content.split('\n')
        result_lines = []
        in_field = False
        
        for i, line in enumerate(lines):
            # Check if this is the start of our target field
            if line.strip() == f'## {field_name}':
                in_field = True
                continue
            
            # If we're in the field, collect lines until we hit another ## (H2)
            if in_field:
                # Stop when we hit another ## section (H2 level exactly, not H3 or H4)
                # H2 starts with exactly '## ' (two hashes + space)
                # H3 starts with '### ' (three hashes + space)
                # H4 starts with '#### ' (four hashes + space)
                if line.startswith('## ') and not line.startswith('### ') and not line.startswith('#### '):
                    break
                result_lines.append(line)
        
        # Join and strip trailing whitespace
        field_content = '\n'.join(result_lines).strip()
        
        return field_content
    
    @staticmethod
    def extract_field_with_line_info(content, field_name):
        """
        Extract field content with line number information.
        
        Args:
            content: Full Markdown content
            field_name: Name of field to extract (e.g., 'Name', 'Description')
        
        Returns:
            Dictionary with 'content', 'line_start', 'line_end'
            Returns None for content if field not found
        """
        lines = content.split('\n')
        result_lines = []
        in_field = False
        line_start = None
        line_end = None
        
        for i, line in enumerate(lines, 1):
            # Check for field header
            if line.strip() == f'## {field_name}':
                in_field = True
                line_start = i
                continue
            
            # Collect field content until next ## section
            if in_field:
                if line.startswith('## ') and not line.startswith('### ') and not line.startswith('#### '):
                    line_end = i - 1
                    break
                result_lines.append(line)
        
        if not in_field:
            return {'content': None, 'line_start': None, 'line_end': None}
        
        if line_end is None:
            line_end = len(lines)
        
        field_content = '\n'.join(result_lines).strip()
        
        return {
            'content': field_content,
            'line_start': line_start,
            'line_end': line_end
        }
    
    # ==================== MARKDOWN CONVERSION ====================
    
    @staticmethod
    def convert_markdown_to_html(text):
        """
        Convert Markdown text to HTML.
        
        CRITICAL: Only allows semantic HTML tags:
        - <h3>, <h4> for headers
        - <p> for paragraphs
        - <ul>, <ol>, <li> for lists
        - <strong>, <em> for emphasis
        
        NO <br> tags allowed in output - must be converted to proper semantic structure.
        
        Args:
            text: Markdown text to convert
        
        Returns:
            HTML string
        """
        if not text:
            return ''

        # Convert Markdown to HTML WITHOUT nl2br extension
        # nl2br was converting every newline to <br>, which was breaking semantic structure
        html = md_lib.markdown(text, extensions=['extra'])

        # AGGRESSIVE: Remove ALL remaining <br> tags (they should never exist)
        # Handles all variations: <br>, <br/>, <br />, <br  />
        html = re.sub(r'<br\s*/?>', '', html)
        
        # Clean up any multiple spaces created by <br> removal
        html = re.sub(r'\n\s*\n', '\n', html)

        # Replace deprecated tags with semantic alternatives
        html = re.sub(r'<b>(.*?)</b>', r'<strong>\1</strong>', html)
        html = re.sub(r'<i>(.*?)</i>', r'<em>\1</em>', html)

        return html
    
    @staticmethod
    def convert_html_to_markdown(html):
        """
        Convert HTML to Markdown using markdownify.
        Removes HTML tags, decodes entities, and formats according to seoAi.chatmode.md rules.
        
        Formatting rules:
        - Lists use "-" instead of "*"
        - Blank line BEFORE lists (but NOT between list items)
        - H3 for section headers, H4 for subsections
        - Bold for emphasis on key terms
        - No emojis or special characters
        
        Args:
            html: HTML string to convert
        
        Returns:
            Markdown string (plain text with Markdown formatting for emphasis/lists)
        """
        if not html:
            return ''
        
        import html as html_module
        import re
        
        # First, decode HTML entities
        text = html_module.unescape(html)
        
        # Then try markdownify for better Markdown conversion
        try:
            from markdownify import markdownify as md
            # markdownify works on decoded HTML
            markdown_text = md(text).strip()
        except (ImportError, Exception):
            # Fallback if markdownify fails
            markdown_text = text
        
        # Remove any remaining HTML tags aggressively
        markdown_text = re.sub(r'<[^>]+>', '', markdown_text)
        
        # Convert "*" list markers to "-" (seoAi.chatmode.md requirement)
        # Pattern: lines starting with "* " become "- "
        markdown_text = re.sub(r'^\* ', '- ', markdown_text, flags=re.MULTILINE)
        
        # AGGRESSIVE: Remove blank lines between list items
        # Pattern: "- item\n\n- item" → "- item\n- item"
        # Repeat until no more matches (handles multiple blank lines)
        prev = None
        while prev != markdown_text:
            prev = markdown_text
            markdown_text = re.sub(r'(^- [^\n]+)\n\n+(- )', r'\1\n\2', markdown_text, flags=re.MULTILINE)
        
        # Ensure blank line BEFORE first list (exactly one blank line)
        # Look for: non-list content followed immediately by a list
        # Pattern: "text\n- " → "text\n\n- "
        # Only replace if there's NOT already a blank line
        markdown_text = re.sub(r'([^\n-])\n(- )', r'\1\n\n\2', markdown_text)
        
        # Clean up multiple consecutive blank lines (keep max 2)
        markdown_text = re.sub(r'\n\n\n+', '\n\n', markdown_text)
        
        # Convert __text__ to **text** (ensure bold consistency)
        markdown_text = re.sub(r'__([^_]+)__', r'**\1**', markdown_text)
        
        # Final cleanup
        markdown_text = markdown_text.strip()
        
        return markdown_text
    
    @staticmethod
    def create_product_markdown(product, convert_html=True):
        """
        Convert product dictionary to Markdown format (for extraction).
        
        Used during extraction phase to create markdown files from database.
        
        Args:
            product: Dictionary with product data from database
                    Must have: product_id, language_id, name, summary, description,
                              meta_title, meta_description, meta_keyword
            convert_html: If True, converts HTML description to Markdown.
                          If False, keeps raw HTML.
        
        Returns:
            Formatted markdown string
        """
        markdown_content = f"# {product['name'] or 'Unnamed Product'}\n\n"
        markdown_content += "> Edit the content below to optimize for SEO.\n"
        markdown_content += "> After editing, run update operations to apply changes.\n\n"
        markdown_content += "---\n\n"
        markdown_content += f"**Product ID:** {product['product_id']}\n\n---\n\n"
        
        markdown_content += f"## Name\n{product['name'] or ''}\n\n"
        markdown_content += f"## Summary\n{product['summary'] or ''}\n\n"
        
        description = product['description'] or ''
        if convert_html:
            description_content = MarkdownManager.convert_html_to_markdown(description) if description else ''
        else:
            description_content = description
            
        markdown_content += f"## Description\n{description_content}\n\n"
        
        markdown_content += f"## Meta Title\n{product['meta_title'] or ''}\n\n"
        markdown_content += f"## Meta Description\n{product['meta_description'] or ''}\n\n"
        markdown_content += f"## Meta Keywords\n{product['meta_keyword'] or ''}\n\n"
        
        return markdown_content
    
    # ==================== VALIDATION ====================
    
    @staticmethod
    def validate_file(file_path):
        """
        Comprehensive validation of a product Markdown file.
        
        Args:
            file_path: Path to the markdown file
        
        Raises:
            MarkdownValidationError: If any validation fails
        
        Returns:
            Dictionary with validation results (product_id, language_id, fields_status)
        """
        try:
            content = Path(file_path).read_text(encoding='utf-8')
        except Exception as e:
            raise MarkdownValidationError(
                f"No se pudo leer el archivo: {str(e)}",
                file_path=file_path
            )
        
        # Extract product ID for error reporting
        product_id_match = re.search(MarkdownManager.PRODUCT_ID_PATTERN, content)
        product_id = int(product_id_match.group(1)) if product_id_match else None
        
        # Validate structure
        MarkdownManager._validate_structure(content, file_path, product_id)
        
        # Validate for HTML tags
        MarkdownManager._validate_no_html(content, file_path, product_id)
        
        # Validate required fields
        MarkdownManager._validate_required_fields(content, file_path, product_id)
        
        return {
            'file_path': file_path,
            'product_id': product_id,
            'status': 'valid'
        }
    
    @staticmethod
    def _validate_structure(content, file_path, product_id):
        """
        Validate basic Markdown structure.
        
        Checks:
        - Product ID and Language ID presence
        - Well-formed section headers (## format)
        - Proper field names
        
        Raises:
            MarkdownValidationError: If structure is invalid
        """
        lines = content.split('\n')
        
        # Check Product ID
        if not re.search(MarkdownManager.PRODUCT_ID_PATTERN, content):
            raise MarkdownValidationError(
                "Falta el identificador de producto (**Product ID:**)",
                file_path=file_path,
                product_id=product_id
            )
        
        # Validate section headers are well-formed
        for line_num, line in enumerate(lines, 1):
            if line.startswith('##'):
                # Check for malformed headers (## without space, or multiple # without pattern)
                if not re.match(r'^#{2,4} .+', line):
                    raise MarkdownValidationError(
                        f"Encabezado malformado: '{line.strip()}' (debe ser ## Nombre, ### Nombre, o #### Nombre)",
                        file_path=file_path,
                        line_number=line_num,
                        product_id=product_id
                    )
    
    @staticmethod
    def _validate_no_html(content, file_path, product_id):
        """
        Detect and report any HTML tags in the content.
        
        Raises:
            MarkdownValidationError: If HTML tags are found
        """
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            # Skip comment lines (HTML comments are allowed)
            if line.strip().startswith('<!--'):
                continue
            
            # Look for HTML tags (but not markdown emphasis markers)
            html_matches = re.finditer(MarkdownManager.HTML_TAG_PATTERN, line)
            for match in html_matches:
                tag = match.group(0)
                raise MarkdownValidationError(
                    f"Se encontró etiqueta HTML: '{tag}'. "
                    f"Usa Markdown puro (sin HTML). "
                    f"Ejemplos: usa **texto** para negrita, *texto* para énfasis, o ### Título para encabezados.",
                    file_path=file_path,
                    line_number=line_num,
                    product_id=product_id
                )
    
    @staticmethod
    def _validate_required_fields(content, file_path, product_id):
        """
        Validate that all required fields are present and non-empty.
        
        Required fields: Name, Summary, Description, Meta Title, Meta Description, Meta Keywords
        
        Raises:
            MarkdownValidationError: If any required field is missing or empty
        """
        for field_name in MarkdownManager.REQUIRED_FIELDS:
            field_content = MarkdownManager.extract_field_with_line_info(content, field_name)
            
            if field_content['content'] is None:
                raise MarkdownValidationError(
                    f"Campo requerido no encontrado: '{field_name}'",
                    file_path=file_path,
                    product_id=product_id
                )
            
            if not field_content['content'].strip():
                raise MarkdownValidationError(
                    f"Campo requerido vacío: '{field_name}' (en línea {field_content['line_start']})",
                    file_path=file_path,
                    line_number=field_content['line_start'],
                    product_id=product_id
                )
    
    @staticmethod
    def detect_field_errors(content, file_path, product_id):
        """
        Comprehensive field validation with detailed error reporting.
        
        Args:
            content: Full Markdown content
            file_path: Path to file
            product_id: Product ID
        
        Returns:
            List of error messages (empty if all valid)
        """
        errors = []
        
        for field_name in MarkdownManager.REQUIRED_FIELDS:
            field_info = MarkdownManager.extract_field_with_line_info(content, field_name)
            
            if field_info['content'] is None:
                errors.append(
                    f"❌ Campo '{field_name}' no encontrado en producto {product_id}"
                )
            elif not field_info['content'].strip():
                errors.append(
                    f"❌ Campo '{field_name}' vacío en producto {product_id} (línea {field_info['line_start']})"
                )
        
        return errors
    
    @staticmethod
    def validate_multiple_files(file_paths):
        """
        Validate multiple Markdown files and collect all errors.
        
        Args:
            file_paths: List of file paths to validate
        
        Returns:
            Dictionary with 'valid' (list of valid files) and 'errors' (list of error dicts)
        """
        valid_files = []
        errors = []
        
        for file_path in file_paths:
            try:
                MarkdownManager.validate_file(file_path)
                valid_files.append(file_path)
            except MarkdownValidationError as e:
                errors.append({
                    'file': file_path,
                    'product_id': e.product_id,
                    'message': e.message,
                    'line': e.line_number,
                    'full_error': str(e)
                })
        
        return {
            'valid': valid_files,
            'errors': errors,
            'summary': {
                'total': len(file_paths),
                'valid_count': len(valid_files),
                'error_count': len(errors)
            }
        }

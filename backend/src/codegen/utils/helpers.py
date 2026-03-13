"""
Helper utilities for code generation
"""

import re


def sanitize_module_name(name: str) -> str:
    """
    Sanitize a name for use as a Python module name
    
    Args:
        name: The name to sanitize
        
    Returns:
        A valid Python module name
    """
    if not name:
        return 'agent'
    
    # Convert to string, lowercase, and trim
    sanitized = str(name).lower().strip()
    
    # Replace non-alphanumeric characters with underscores
    sanitized = re.sub(r'[^a-z0-9]+', '_', sanitized)
    
    # Remove leading/trailing underscores
    sanitized = sanitized.strip('_')
    
    # Prefix with underscore if starts with digit
    if sanitized and sanitized[0].isdigit():
        sanitized = '_' + sanitized
    
    # Return 'agent' if empty after sanitization
    return sanitized if sanitized else 'agent'


def format_python_list(items: list) -> str:
    """
    Format a Python list for code generation
    
    Args:
        items: List of items to format
        
    Returns:
        Formatted Python list string
    """
    if not items:
        return '[]'
    
    quoted_items = [f"'{item}'" for item in items]
    return f"[{', '.join(quoted_items)}]"


def escape_string(s: str) -> str:
    """
    Escape a string for use in Python code
    
    Args:
        s: String to escape
        
    Returns:
        Escaped string
    """
    if not s:
        return ''
    
    # Escape backslashes and quotes
    s = s.replace('\\', '\\\\')
    s = s.replace('"', '\\"')
    s = s.replace("'", "\\'")
    
    return s


def indent_code(code: str, spaces: int = 4) -> str:
    """
    Indent code by a specified number of spaces
    
    Args:
        code: Code to indent
        spaces: Number of spaces to indent
        
    Returns:
        Indented code
    """
    if not code:
        return ''
    
    indent = ' ' * spaces
    lines = code.split('\n')
    return '\n'.join([indent + line if line.strip() else line for line in lines])


#!/usr/bin/env python3
"""
Centralized logging module for SEO-processor.
Provides consistent emoji-prefixed output across the entire application.

Usage:
    from logger import log
    log.success("Operation completed")
    log.error("Something went wrong")
    log.info("Processing...")
"""

class Logger:
    """Centralized logging with emoji prefixes for consistent output."""
    
    # Emoji constants for consistent output
    SUCCESS = "✅"
    ERROR = "❌"
    INFO = "ℹ️"
    WARNING = "⚠️"
    FOLDER = "📁"
    FILE = "📝"
    PREVIEW = "🔍"
    HEADER = "📋"
    UP_ARROW = "📥"
    CHECKMARK = "✓"
    LIGHTBULB = "💡"
    PACKAGE = "📦"
    FOCUS = "📌"
    WAVE = "👋"
    
    @staticmethod
    def success(message):
        """Log success message."""
        print(f"{Logger.SUCCESS} {message}")
    
    @staticmethod
    def error(message):
        """Log error message."""
        print(f"{Logger.ERROR} {message}")
    
    @staticmethod
    def info(message):
        """Log informational message."""
        print(f"{Logger.INFO} {message}")
    
    @staticmethod
    def warning(message):
        """Log warning message."""
        print(f"{Logger.WARNING} {message}")
    
    @staticmethod
    def folder(message):
        """Log folder-related message."""
        print(f"{Logger.FOLDER} {message}")
    
    @staticmethod
    def file(message):
        """Log file-related message."""
        print(f"{Logger.FILE} {message}")
    
    @staticmethod
    def preview(message):
        """Log preview/analysis message."""
        print(f"{Logger.PREVIEW} {message}")
    
    @staticmethod
    def header(message):
        """Log header message."""
        print(f"{Logger.HEADER} {message}")
    
    @staticmethod
    def upload(message):
        """Log upload/extraction message."""
        print(f"{Logger.UP_ARROW} {message}")
    
    @staticmethod
    def item(message):
        """Log item/check message."""
        print(f"{Logger.CHECKMARK} {message}")
    
    @staticmethod
    def hint(message):
        """Log hint/suggestion message."""
        print(f"{Logger.LIGHTBULB} {message}")
    
    @staticmethod
    def package(message):
        """Log package/dump message."""
        print(f"{Logger.PACKAGE} {message}")
    
    @staticmethod
    def focus(message):
        """Log focus/selection message."""
        print(f"{Logger.FOCUS} {message}")
    
    @staticmethod
    def goodbye(message):
        """Log goodbye message."""
        print(f"{Logger.WAVE} {message}")
    
    @staticmethod
    def plain(message):
        """Print plain message without emoji."""
        print(message)
    
    @staticmethod
    def separator(width=60):
        """Print a separator line."""
        print("=" * width)
    
    @staticmethod
    def header_section(title, width=60):
        """Print a formatted header section."""
        Logger.separator(width)
        print(f"  {title}")
        Logger.separator(width)
        print()


# Global logger instance
log = Logger()

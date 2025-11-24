"""
Structured Logging with Context
Improved logging with structured data and context tracking
"""

import logging
import json
import time
from datetime import datetime
from typing import Any, Dict, Optional
from pathlib import Path
import sys


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured JSON logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": self.formatException(record.exc_info)
            }
        
        # Add extra fields from context
        if hasattr(record, "context"):
            log_data["context"] = record.context
        
        return json.dumps(log_data, default=str)


class ContextLogger:
    """Logger with automatic context tracking"""
    
    def __init__(self, name: str, log_file: Optional[str] = None):
        self.logger = logging.getLogger(name)
        self.context: Dict[str, Any] = {}
        
        # Set up handlers if not already configured
        if not self.logger.handlers:
            self._setup_handlers(log_file)
    
    def _setup_handlers(self, log_file: Optional[str]):
        """Configure logging handlers"""
        # Console handler with human-readable format
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler with structured JSON format
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(StructuredFormatter())
            self.logger.addHandler(file_handler)
        
        self.logger.setLevel(logging.DEBUG)
    
    def add_context(self, **kwargs):
        """Add persistent context to all future log entries"""
        self.context.update(kwargs)
    
    def clear_context(self):
        """Clear all context"""
        self.context.clear()
    
    def _log(self, level: int, msg: str, **kwargs):
        """Internal log method with context"""
        extra = {"context": {**self.context, **kwargs}}
        self.logger.log(level, msg, extra=extra)
    
    def debug(self, msg: str, **kwargs):
        """Log debug message with context"""
        self._log(logging.DEBUG, msg, **kwargs)
    
    def info(self, msg: str, **kwargs):
        """Log info message with context"""
        self._log(logging.INFO, msg, **kwargs)
    
    def warning(self, msg: str, **kwargs):
        """Log warning message with context"""
        self._log(logging.WARNING, msg, **kwargs)
    
    def error(self, msg: str, **kwargs):
        """Log error message with context"""
        self._log(logging.ERROR, msg, **kwargs)
    
    def critical(self, msg: str, **kwargs):
        """Log critical message with context"""
        self._log(logging.CRITICAL, msg, **kwargs)
    
    def exception(self, msg: str, **kwargs):
        """Log exception with traceback and context"""
        extra = {"context": {**self.context, **kwargs}}
        self.logger.exception(msg, extra=extra)


class LogTimer:
    """Context manager for timing operations with logging"""
    
    def __init__(self, logger: ContextLogger, operation: str, **context):
        self.logger = logger
        self.operation = operation
        self.context = context
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        self.logger.info(f"Starting: {self.operation}", **self.context)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time
        
        if exc_type:
            self.logger.error(
                f"Failed: {self.operation}",
                elapsed_seconds=elapsed,
                error=str(exc_val),
                **self.context
            )
        else:
            self.logger.info(
                f"Completed: {self.operation}",
                elapsed_seconds=elapsed,
                **self.context
            )


def get_logger(name: str, log_file: Optional[str] = "app.log") -> ContextLogger:
    """
    Get or create a context logger
    
    Args:
        name: Logger name (typically __name__)
        log_file: Optional log file path
    
    Returns:
        ContextLogger instance
    """
    return ContextLogger(name, log_file)


# Usage examples
if __name__ == "__main__":
    # Create logger
    logger = get_logger(__name__, "example.log")
    
    # Add persistent context
    logger.add_context(user="harish", session_id="abc123")
    
    # Simple logging
    logger.info("Application started")
    logger.debug("Debug information", component="indexer")
    logger.warning("Low disk space", available_gb=5.2)
    
    # Timed operation
    with LogTimer(logger, "Build FAISS index", docs_count=150):
        time.sleep(0.5)  # Simulate work
    
    # Error logging
    try:
        raise ValueError("Invalid configuration")
    except Exception as e:
        logger.exception("Configuration error", config_file=".env")
    
    # Structured query logging
    logger.info(
        "Query processed",
        query="What is machine learning?",
        sources_found=5,
        response_time_ms=234,
        used_cache=False
    )
    
    print("\n✅ Check 'example.log' for structured JSON logs")

"""
Logging configuration for the Business Age Detection and Scoring Tool.

This module sets up structured logging with both file and console handlers,
configurable log levels, and formatted output for debugging and monitoring.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from src.config import Config


def setup_logging(config: Optional[Config] = None) -> logging.Logger:
    """
    Set up logging configuration for the application.
    
    Args:
        config: Configuration object. If None, uses default configuration.
    
    Returns:
        Configured logger instance.
    """
    if config is None:
        from src.config import config as default_config
        config = default_config
    
    # Create logger
    logger = logging.getLogger("business_age_detection")
    
    # Set log level
    log_level = getattr(logging, config.logging.logLevel.upper(), logging.INFO)
    logger.setLevel(log_level)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(config.logging.logFormat)
    
    # File handler
    log_file_path = Path(config.logging.logFile)
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    file_handler = logging.FileHandler(log_file_path)
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler (optional)
    if config.logging.logToConsole:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    logger.info("Logging initialized")
    logger.debug(f"Log level: {config.logging.logLevel}")
    logger.debug(f"Log file: {config.logging.logFile}")
    
    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance.
    
    Args:
        name: Logger name. If None, returns the root application logger.
    
    Returns:
        Logger instance.
    """
    if name is None:
        return logging.getLogger("business_age_detection")
    return logging.getLogger(f"business_age_detection.{name}")


class LoggerMixin:
    """
    Mixin class to add logging capabilities to any class.
    
    Usage:
        class MyClass(LoggerMixin):
            def my_method(self):
                self.logger.info("Doing something")
    """
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        class_name = self.__class__.__name__
        return get_logger(class_name)

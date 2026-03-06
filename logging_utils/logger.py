"""
Logging configuration for EdgeVision Aid.
Sets up a rotating file handler to keep log sizes bounded.
"""
import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(name: str, log_dir: str = "logs", max_bytes: int = 5242880, backup_count: int = 3) -> logging.Logger:
    """
    Configures and returns a logger with a rotating file handler and a console handler.
    
    Args:
        name: The name of the logger (usually __name__).
        log_dir: Directory to store log files.
        max_bytes: Maximum size of a log file before rotation.
        backup_count: Number of backup log files to keep.

    Returns:
        A configured logging.Logger instance.
    """
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "edgevision.log")

    logger = logging.getLogger(name)
    
    # Only configure if it hasn't been configured yet to avoid duplicate handlers
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)

        # Create handlers
        file_handler = RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=backup_count
        )
        file_handler.setLevel(logging.DEBUG)

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        # Create formater and add to handlers
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        # Add handlers to logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger

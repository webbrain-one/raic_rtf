
import logging
import logging.handlers
import os
import sys

# Define constants
LOG_FILE = "raic_app.log"
MAX_BYTES = 5 * 1024 * 1024  # 5 MB
BACKUP_COUNT = 5
FORMAT_STR = "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

class CustomFormatter(logging.Formatter):
    grey = "\x1b[38;20m"
    blue = "\x1b[34;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"
    format_str = FORMAT_STR

    FORMATS = {
        logging.DEBUG: grey + format_str + reset,
        logging.INFO: blue + format_str + reset,
        logging.WARNING: yellow + format_str + reset,
        logging.ERROR: red + format_str + reset,
        logging.CRITICAL: bold_red + format_str + reset
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt, datefmt=DATE_FORMAT)
        return formatter.format(record)

def setup_logger(name="RAIC_App", log_dir=None):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    if logger.hasHandlers():
        logger.handlers.clear()

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(CustomFormatter())
    console_handler.setLevel(logging.INFO)
    logger.addHandler(console_handler)

    if log_dir:
        update_log_file(name, log_dir)
    
    return logger

def update_log_file(name, log_dir):
    logger = logging.getLogger(name)
    
    # Remove old file handlers
    new_handlers = []
    for h in logger.handlers:
        if isinstance(h, logging.handlers.RotatingFileHandler):
            h.close()
        else:
            new_handlers.append(h)
    logger.handlers = new_handlers

    # Add new file handler
    try:
        os.makedirs(log_dir, exist_ok=True)
        file_path = os.path.join(log_dir, LOG_FILE)
        file_handler = logging.handlers.RotatingFileHandler(
            file_path, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding='utf-8'
        )
        file_handler.setFormatter(logging.Formatter(FORMAT_STR, datefmt=DATE_FORMAT))
        file_handler.setLevel(logging.DEBUG)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Failed to setup file handler at {log_dir}: {e}")

# Initial logger with temporary console-only or default path
logger = setup_logger()
base_appdata = os.path.join(os.environ.get('LOCALAPPDATA', os.getcwd()), 'RAIC', 'logs')
update_log_file("RAIC_App", base_appdata)

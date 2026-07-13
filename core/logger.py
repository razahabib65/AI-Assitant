# =============================================================
# core/logger.py — Centralized Logging for RAZA AI
# =============================================================

import logging
import os
from datetime import datetime

# Ensure logs directory exists at the root of the project
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Generate a log file name based on the current date
log_file = os.path.join(LOG_DIR, f"raza_{datetime.now().strftime('%Y-%m-%d')}.log")

# Create a custom logger
logger = logging.getLogger("RAZA_AI")
logger.setLevel(logging.DEBUG)

# Create handlers
c_handler = logging.StreamHandler()
f_handler = logging.FileHandler(log_file, encoding='utf-8')

# Set levels for handlers
c_handler.setLevel(logging.INFO)  # Console shows INFO and above
f_handler.setLevel(logging.DEBUG) # File shows everything

# Create formatters and add it to handlers
c_format = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')
f_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

c_handler.setFormatter(c_format)
f_handler.setFormatter(f_format)

# Add handlers to the logger (prevent duplicate handlers if module is reloaded)
if not logger.handlers:
    logger.addHandler(c_handler)
    logger.addHandler(f_handler)

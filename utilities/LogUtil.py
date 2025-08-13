import logging
import os
import time



import logging
from datetime import datetime
from pathlib import Path

class Logger:
    def __init__(self, loggername, loglevel=logging.INFO):
        self.logger = logging.getLogger(loggername)
        self.logger.setLevel(loglevel)
        # Ensure logs directory exists relative to project root
        root = Path(__file__).resolve().parents[1]
        logs_dir = root / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_file = logs_dir / f"log{datetime.now():%Y-%m-%d}.txt"

        # Avoid duplicate handlers in case of re-imports
        if not any(isinstance(h, logging.FileHandler) and getattr(h, 'baseFilename', '') == str(log_file) for h in self.logger.handlers):
            fh = logging.FileHandler(log_file, mode="a", encoding="utf-8")
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(name)s - %(message)s')
            fh.setFormatter(formatter)
            self.logger.addHandler(fh)

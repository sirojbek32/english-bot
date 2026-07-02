import sys
import os
from loguru import logger

def setup_logger():
    # Logs papkasini yaratamiz
    os.makedirs("logs", exist_ok=True)
    
    # Konsol logger sozlamalari
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    
    # Fayl logger sozlamalari (har kuni yangi fayl, siqish va 30 kun saqlash)
    logger.add(
        "logs/bot_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="00:00",
        retention="30 days",
        compression="zip",
        encoding="utf-8"
    )

setup_logger()

from loguru import logger
from core.config import settings
import sys
import os

log_dir="logs"

if not os.path.exists(log_dir):
    os.makedirs(log_dir)

logger.remove()

logger.add(
    sink=sys.stdout,
    colorize=True,
    format="<green> {time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level:<8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level=settings.LOG_LEVEL
)

logger.add(
    sink="logs/bot.log",
    rotation="10 MB",
    retention="30 days",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level:<8} | {name}:{level}-{message}",
    level=settings.LOG_LEVEL
)
"""
日志管理工具
"""
from loguru import logger
from pathlib import Path
import sys
from config import LOG_CONFIG, BASE_DIR

def setup_logger():
    """配置日志"""
    # 移除默认处理器
    logger.remove()

    # 确保日志目录存在
    log_dir = BASE_DIR / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)

    # 控制台输出
    logger.add(
        sys.stdout,
        level=LOG_CONFIG['level'],
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True
    )

    # 文件输出 - 处理文件被锁定的情况
    try:
        logger.add(
            LOG_CONFIG['log_file'],
            level=LOG_CONFIG['level'],
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation=LOG_CONFIG['rotation'],
            retention=LOG_CONFIG['retention'],
            encoding='utf-8'
        )
    except PermissionError:
        # 文件被锁定时，只输出到控制台
        logger.warning(f"日志文件被锁定，仅输出到控制台: {LOG_CONFIG['log_file']}")

    return logger

# 初始化日志
log = setup_logger()

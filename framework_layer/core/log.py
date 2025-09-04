 
import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logging(log_dir: str = None, level: int = logging.INFO, file_max_size: int = 10 * 1024 * 1024, file_count: int = 5):
    """配置日志系统：控制台+文件输出，自动轮转"""
    log_dir = log_dir or os.path.join(os.path.dirname(__file__), "..", "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "automation.log")

    # 配置根日志
    logger = logging.getLogger()
    logger.setLevel(level)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = logging.Formatter("%(asctime)s-%(name)s-%(levelname)s-%(message)s")
    console_handler.setFormatter(console_formatter)

    # 文件处理器（带轮转）
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=file_max_size,
        backupCount=file_count
    )
    file_handler.setLevel(level)
    file_formatter = logging.Formatter("%(asctime)s-%(name)s-%(levelname)s-%(message)s")
    file_handler.setFormatter(file_formatter)

    # 添加处理器
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger

# 初始化日志（导入时自动执行）
logger = setup_logging()
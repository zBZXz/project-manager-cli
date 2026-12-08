"""统一日志配置模块

提供 get_logger(name) 函数，同时将日志输出到控制台与日志文件（logs/app.log）。
"""

import logging
from pathlib import Path

# 日志目录与文件位置：project_manager/logs/app.log
LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_FILE = LOG_DIR / "app.log"


def get_logger(name: str = "project_manager") -> logging.Logger:
    """获取已配置好的 Logger 实例。

    参数：
        name: 日志记录器名称，推荐在各模块中传入 __name__，
              这样日志里会自动显示是哪个模块输出的。
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # 仅在尚未绑定处理器时添加，防止多次调用 get_logger 导致同一条日志重复打印
    if not logger.handlers:
        # 延迟到真正创建日志处理器时再建目录，避免仅导入模块就产生副作用
        LOG_DIR.mkdir(parents=True, exist_ok=True)

        # 定义日志输出格式：时间 | 级别 | 模块名 | 具体消息
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # 1. 控制台处理器（输出到终端）
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        # 2. 文件处理器（追加写入到 app.log，指定 utf-8 防止中文乱码）
        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger

 
import os
import json
import logging
from typing import Dict, List, Any

class IOHelper:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def read_json(self, file_path: str) -> Optional[Dict]:
        """读取JSON文件"""
        try:
            if not os.path.exists(file_path):
                self.logger.warning(f"JSON文件不存在: {file_path}")
                return None
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"读取JSON文件失败: {str(e)} | 路径: {file_path}")
            return None

    def write_json(self, file_path: str, data: Any, indent: int = 4) -> bool:
        """写入JSON文件"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=indent)
            self.logger.info(f"JSON文件写入成功: {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"写入JSON文件失败: {str(e)} | 路径: {file_path}")
            return False

    def read_lines(self, file_path: str) -> List[str]:
        """按行读取文件"""
        try:
            if not os.path.exists(file_path):
                self.logger.warning(f"文件不存在: {file_path}")
                return []
            with open(file_path, "r", encoding="utf-8") as f:
                return [line.strip() for line in f.readlines()]
        except Exception as e:
            self.logger.error(f"读取文件失败: {str(e)} | 路径: {file_path}")
            return []

    def create_dir(self, dir_path: str) -> bool:
        """创建目录（递归）"""
        try:
            os.makedirs(dir_path, exist_ok=True)
            self.logger.info(f"目录创建成功: {dir_path}")
            return True
        except Exception as e:
            self.logger.error(f"创建目录失败: {str(e)} | 路径: {dir_path}")
            return False
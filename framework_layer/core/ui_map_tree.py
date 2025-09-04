 
import yaml
import os
import logging
from typing import Dict, Any, Optional

class UIMapTree:
    def __init__(self, map_path: str = None):
        """初始化UI元素映射树，加载元素定位配置"""
        self.map_path = map_path or os.path.join(os.path.dirname(__file__), "..", "ui_map.yaml")
        self.ui_map = {}
        self.logger = logging.getLogger(__name__)
        self.load_ui_map()

    def load_ui_map(self) -> bool:
        """加载UI元素映射的YAML文件"""
        try:
            if os.path.exists(self.map_path):
                with open(self.map_path, "r", encoding="utf-8") as f:
                    self.ui_map = yaml.safe_load(f) or {}
                self.logger.info(f"UI元素映射加载成功: {self.map_path}")
                return True
            self.logger.warning(f"UI元素映射文件不存在: {self.map_path}")
            return False
        except Exception as e:
            self.logger.error(f"加载UI元素映射失败: {str(e)}")
            return False

    def get_locator(self, element_path: str) -> Optional[Dict]:
        """获取元素定位器（支持层级路径，如 'login.username'）"""
        keys = element_path.split(".")
        current = self.ui_map
        try:
            for key in keys:
                current = current[key]
            return current
        except (KeyError, TypeError):
            self.logger.debug(f"UI元素 {element_path} 不存在")
            return None
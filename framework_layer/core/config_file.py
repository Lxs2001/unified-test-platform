 
import yaml
import os
import logging
from typing import Dict, Any, Optional

class ConfigFile:
    def __init__(self, config_path: str = None):
        """初始化配置管理器，默认加载 `config.yaml`"""
        self.config = {}
        self.config_path = config_path or os.path.join(os.path.dirname(__file__), "..", "config.yaml")
        self.logger = logging.getLogger(__name__)
        self.load_config()

    def load_config(self) -> bool:
        """加载YAML配置文件"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, "r", encoding="utf-8") as f:
                    self.config = yaml.safe_load(f) or {}
                self.logger.info(f"配置文件加载成功: {self.config_path}")
                return True
            self.logger.warning(f"配置文件不存在: {self.config_path}")
            return False
        except Exception as e:
            self.logger.error(f"加载配置文件失败: {str(e)}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项，支持层级键（如 'db.host'）"""
        keys = key.split(".")
        value = self.config
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            self.logger.debug(f"配置项 {key} 不存在，返回默认值: {default}")
            return default
 
import os
import yaml
import json
from typing import Dict, Any, Optional
import logging
from pathlib import Path

class ConfigManager:
    """统一的配置管理类，支持多种格式的配置文件"""
    
    def __init__(self, config_dir: str = 'config'):
        self.config_dir = Path(config_dir)
        self.configs: Dict[str, Any] = {}
        self.logger = logging.getLogger(__name__)
        
        # 确保配置目录存在
        self.config_dir.mkdir(exist_ok=True)
    
    def load_config(self, config_name: str, config_type: str = 'yaml') -> Optional[Dict[str, Any]]:
        """加载配置文件"""
        config_file = self.config_dir / f"{config_name}.{config_type}"
        
        if not config_file.exists():
            self.logger.warning(f"Config file not found: {config_file}")
            return None
        
        try:
            if config_type == 'yaml':
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
            elif config_type == 'json':
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            elif config_type == 'ini':
                # 简单的INI文件解析
                config = {}
                with open(config_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            if '=' in line:
                                key, value = line.split('=', 1)
                                config[key.strip()] = value.strip()
            else:
                raise ValueError(f"Unsupported config type: {config_type}")
            
            self.configs[config_name] = config
            self.logger.info(f"Loaded config: {config_name}")
            return config
            
        except Exception as e:
            self.logger.error(f"Failed to load config {config_name}: {e}")
            return None
    
    def get_config(self, config_name: str, key: str = None, default: Any = None) -> Any:
        """获取配置值"""
        if config_name not in self.configs:
            self.load_config(config_name)
        
        config = self.configs.get(config_name, {})
        if key is None:
            return config
        
        # 支持嵌套键的访问，如 'database.host'
        keys = key.split('.')
        value = config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set_config(self, config_name: str, key: str, value: Any, config_type: str = 'yaml'):
        """设置配置值"""
        if config_name not in self.configs:
            self.load_config(config_name, config_type)
        
        config = self.configs.get(config_name, {})
        
        # 支持嵌套键的设置
        keys = key.split('.')
        current = config
        for k in keys[:-1]:
            if k not in current or not isinstance(current[k], dict):
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
        self.configs[config_name] = config
        
        # 保存到文件
        self.save_config(config_name, config_type)
    
    def save_config(self, config_name: str, config_type: str = 'yaml'):
        """保存配置到文件"""
        config = self.configs.get(config_name)
        if config is None:
            self.logger.warning(f"No config found for: {config_name}")
            return False
        
        config_file = self.config_dir / f"{config_name}.{config_type}"
        
        try:
            if config_type == 'yaml':
                with open(config_file, 'w', encoding='utf-8') as f:
                    yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
            elif config_type == 'json':
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
            elif config_type == 'ini':
                with open(config_file, 'w', encoding='utf-8') as f:
                    self._write_ini_config(config, f)
            else:
                raise ValueError(f"Unsupported config type: {config_type}")
            
            self.logger.info(f"Saved config: {config_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save config {config_name}: {e}")
            return False
    
    def _write_ini_config(self, config: Dict[str, Any], file_handle):
        """写入INI格式配置"""
        def write_section(section_data, section_name=None):
            if section_name:
                file_handle.write(f"[{section_name}]\n")
            
            for key, value in section_data.items():
                if isinstance(value, dict):
                    write_section(value, key)
                else:
                    file_handle.write(f"{key}={value}\n")
            file_handle.write("\n")
        
        write_section(config)
    
    def get_env_config(self, prefix: str = 'APP_') -> Dict[str, Any]:
        """从环境变量获取配置"""
        env_config = {}
        for key, value in os.environ.items():
            if key.startswith(prefix):
                config_key = key[len(prefix):].lower()
                env_config[config_key] = value
        
        return env_config
    
    def merge_configs(self, base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
        """合并配置（深度合并）"""
        result = base_config.copy()
        
        for key, value in override_config.items():
            if (key in result and 
                isinstance(result[key], dict) and 
                isinstance(value, dict)):
                result[key] = self.merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
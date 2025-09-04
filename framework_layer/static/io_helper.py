 
import os
import json
import yaml
import csv
import pickle
from typing import Dict, List, Any, Optional, Union
import logging
from pathlib import Path
from datetime import datetime

class IOHelper:
    """文件IO操作助手类，支持多种文件格式"""
    
    def __init__(self, base_dir: str = '.'):
        self.base_dir = Path(base_dir)
        self.logger = logging.getLogger(__name__)
        
        # 确保基础目录存在
        self.base_dir.mkdir(exist_ok=True)
    
    def read_file(self, file_path: str, encoding: str = 'utf-8') -> Optional[str]:
        """读取文本文件"""
        full_path = self.base_dir / file_path
        
        try:
            with open(full_path, 'r', encoding=encoding) as f:
                return f.read()
        except Exception as e:
            self.logger.error(f"Failed to read file {file_path}: {e}")
            return None
    
    def write_file(self, file_path: str, content: str, encoding: str = 'utf-8') -> bool:
        """写入文本文件"""
        full_path = self.base_dir / file_path
        
        try:
            # 确保目录存在
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w', encoding=encoding) as f:
                f.write(content)
            return True
        except Exception as e:
            self.logger.error(f"Failed to write file {file_path}: {e}")
            return False
    
    def read_json(self, file_path: str) -> Optional[Union[Dict, List]]:
        """读取JSON文件"""
        content = self.read_file(file_path)
        if content is None:
            return None
        
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON {file_path}: {e}")
            return None
    
    def write_json(self, file_path: str, data: Any, indent: int = 2) -> bool:
        """写入JSON文件"""
        try:
            content = json.dumps(data, indent=indent, ensure_ascii=False)
            return self.write_file(file_path, content)
        except Exception as e:
            self.logger.error(f"Failed to write JSON {file_path}: {e}")
            return False
    
    def read_yaml(self, file_path: str) -> Optional[Union[Dict, List]]:
        """读取YAML文件"""
        content = self.read_file(file_path)
        if content is None:
            return None
        
        try:
            return yaml.safe_load(content)
        except yaml.YAMLError as e:
            self.logger.error(f"Failed to parse YAML {file_path}: {e}")
            return None
    
    def write_yaml(self, file_path: str, data: Any) -> bool:
        """写入YAML文件"""
        try:
            content = yaml.dump(data, default_flow_style=False, allow_unicode=True)
            return self.write_file(file_path, content)
        except Exception as e:
            self.logger.error(f"Failed to write YAML {file_path}: {e}")
            return False
    
    def read_csv(self, file_path: str, delimiter: str = ',') -> Optional[List[Dict[str, Any]]]:
        """读取CSV文件"""
        full_path = self.base_dir / file_path
        
        try:
            with open(full_path, 'r', encoding='utf-8', newline='') as f:
                reader = csv.DictReader(f, delimiter=delimiter)
                return list(reader)
        except Exception as e:
            self.logger.error(f"Failed to read CSV {file_path}: {e}")
            return None
    
    def write_csv(self, file_path: str, data: List[Dict[str, Any]], 
                 fieldnames: List[str] = None) -> bool:
        """写入CSV文件"""
        full_path = self.base_dir / file_path
        
        try:
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            if not fieldnames and data:
                fieldnames = list(data[0].keys())
            
            with open(full_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            self.logger.error(f"Failed to write CSV {file_path}: {e}")
            return False
    
    def read_pickle(self, file_path: str) -> Optional[Any]:
        """读取Pickle文件"""
        full_path = self.base_dir / file_path
        
        try:
            with open(full_path, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            self.logger.error(f"Failed to read pickle {file_path}: {e}")
            return None
    
    def write_pickle(self, file_path: str, data: Any) -> bool:
        """写入Pickle文件"""
        full_path = self.base_dir / file_path
        
        try:
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'wb') as f:
                pickle.dump(data, f)
            return True
        except Exception as e:
            self.logger.error(f"Failed to write pickle {file_path}: {e}")
            return False
    
    def list_files(self, directory: str = '', pattern: str = '*') -> List[Path]:
        """列出文件"""
        dir_path = self.base_dir / directory
        return list(dir_path.glob(pattern))
    
    def file_exists(self, file_path: str) -> bool:
        """检查文件是否存在"""
        return (self.base_dir / file_path).exists()
    
    def create_directory(self, directory: str) -> bool:
        """创建目录"""
        dir_path = self.base_dir / directory
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
            return True
        except Exception as e:
            self.logger.error(f"Failed to create directory {directory}: {e}")
            return False
    
    def delete_file(self, file_path: str) -> bool:
        """删除文件"""
        full_path = self.base_dir / file_path
        
        try:
            if full_path.exists():
                full_path.unlink()
                return True
            return False
        except Exception as e:
            self.logger.error(f"Failed to delete file {file_path}: {e}")
            return False
    
    def get_file_info(self, file_path: str) -> Optional[Dict[str, Any]]:
        """获取文件信息"""
        full_path = self.base_dir / file_path
        
        if not full_path.exists():
            return None
        
        stat = full_path.stat()
        return {
            'path': str(full_path),
            'size': stat.st_size,
            'created': datetime.fromtimestamp(stat.st_ctime),
            'modified': datetime.fromtimestamp(stat.st_mtime),
            'is_file': full_path.is_file(),
            'is_dir': full_path.is_dir()
        }
    
    def copy_file(self, src_path: str, dest_path: str) -> bool:
        """复制文件"""
        src = self.base_dir / src_path
        dest = self.base_dir / dest_path
        
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            
            with open(src, 'rb') as f_src, open(dest, 'wb') as f_dest:
                f_dest.write(f_src.read())
            return True
        except Exception as e:
            self.logger.error(f"Failed to copy file {src_path} to {dest_path}: {e}")
            return False
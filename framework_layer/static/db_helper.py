 
import sqlite3
import pymysql
import psycopg2
from typing import Dict, List, Any, Optional, Union
import logging
from contextlib import contextmanager

class DBHelper:
    """数据库操作助手类，支持多种数据库"""
    
    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config
        self.db_type = db_config.get('type', 'sqlite')
        self.logger = logging.getLogger(__name__)
    
    @contextmanager
    def get_connection(self):
        """获取数据库连接（上下文管理器）"""
        conn = None
        try:
            if self.db_type == 'sqlite':
                conn = sqlite3.connect(
                    self.db_config.get('database', ':memory:'),
                    check_same_thread=False
                )
                conn.row_factory = sqlite3.Row
            elif self.db_type == 'mysql':
                conn = pymysql.connect(
                    host=self.db_config.get('host', 'localhost'),
                    user=self.db_config.get('user', 'root'),
                    password=self.db_config.get('password', ''),
                    database=self.db_config.get('database'),
                    charset='utf8mb4'
                )
            elif self.db_type == 'postgresql':
                conn = psycopg2.connect(
                    host=self.db_config.get('host', 'localhost'),
                    user=self.db_config.get('user', 'postgres'),
                    password=self.db_config.get('password', ''),
                    database=self.db_config.get('database'),
                    port=self.db_config.get('port', 5432)
                )
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")
            
            yield conn
            conn.commit()
            
        except Exception as e:
            if conn:
                conn.rollback()
            self.logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """执行查询语句"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(query, params or ())
                results = cursor.fetchall()
                
                # 转换为字典列表
                if self.db_type == 'sqlite':
                    return [dict(row) for row in results]
                else:
                    columns = [desc[0] for desc in cursor.description]
                    return [dict(zip(columns, row)) for row in results]
                    
            except Exception as e:
                self.logger.error(f"Query execution error: {e}")
                raise
    
    def execute_update(self, query: str, params: tuple = None) -> int:
        """执行更新语句"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(query, params or ())
                return cursor.rowcount
            except Exception as e:
                self.logger.error(f"Update execution error: {e}")
                raise
    
    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """插入数据"""
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        
        return self.execute_update(query, tuple(data.values()))
    
    def batch_insert(self, table: str, data_list: List[Dict[str, Any]]) -> int:
        """批量插入数据"""
        if not data_list:
            return 0
        
        columns = ', '.join(data_list[0].keys())
        placeholders = ', '.join(['%s'] * len(data_list[0]))
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                values = [tuple(item.values()) for item in data_list]
                cursor.executemany(query, values)
                return cursor.rowcount
            except Exception as e:
                self.logger.error(f"Batch insert error: {e}")
                raise
    
    def update(self, table: str, data: Dict[str, Any], where: str, where_params: tuple = None) -> int:
        """更新数据"""
        set_clause = ', '.join([f"{key} = %s" for key in data.keys()])
        query = f"UPDATE {table} SET {set_clause} WHERE {where}"
        
        params = tuple(data.values()) + (where_params or ())
        return self.execute_update(query, params)
    
    def delete(self, table: str, where: str, where_params: tuple = None) -> int:
        """删除数据"""
        query = f"DELETE FROM {table} WHERE {where}"
        return self.execute_update(query, where_params)
    
    def table_exists(self, table_name: str) -> bool:
        """检查表是否存在"""
        try:
            if self.db_type == 'sqlite':
                query = "SELECT name FROM sqlite_master WHERE type='table' AND name=?"
                result = self.execute_query(query, (table_name,))
            elif self.db_type == 'mysql':
                query = "SHOW TABLES LIKE %s"
                result = self.execute_query(query, (table_name,))
            elif self.db_type == 'postgresql':
                query = "SELECT tablename FROM pg_tables WHERE tablename = %s"
                result = self.execute_query(query, (table_name,))
            
            return len(result) > 0
        except Exception:
            return False
    
    def create_table(self, table_name: str, columns: Dict[str, str], 
                    primary_key: str = None, indexes: List[str] = None):
        """创建表"""
        column_defs = []
        for col_name, col_type in columns.items():
            column_defs.append(f"{col_name} {col_type}")
        
        if primary_key:
            column_defs.append(f"PRIMARY KEY ({primary_key})")
        
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(column_defs)})"
        self.execute_update(query)
        
        # 创建索引
        if indexes:
            for index_col in indexes:
                index_name = f"idx_{table_name}_{index_col}"
                index_query = f"CREATE INDEX IF NOT EXISTS {index_name} ON {table_name} ({index_col})"
                self.execute_update(index_query)
    
    def get_table_info(self, table_name: str) -> List[Dict[str, Any]]:
        """获取表结构信息"""
        try:
            if self.db_type == 'sqlite':
                query = f"PRAGMA table_info({table_name})"
                return self.execute_query(query)
            elif self.db_type == 'mysql':
                query = f"DESCRIBE {table_name}"
                return self.execute_query(query)
            elif self.db_type == 'postgresql':
                query = """
                    SELECT column_name, data_type, is_nullable, column_default
                    FROM information_schema.columns
                    WHERE table_name = %s
                """
                return self.execute_query(query, (table_name,))
        except Exception as e:
            self.logger.error(f"Failed to get table info: {e}")
            return []
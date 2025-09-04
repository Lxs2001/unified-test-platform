import pymysql
import logging
from typing import Dict, List, Tuple, Optional

class DBHelper:
    def __init__(self, db_config: Dict):
        """初始化数据库连接（支持MySQL）"""
        self.db_config = db_config
        self.connection = None
        self.logger = logging.getLogger(__name__)

    def connect(self) -> bool:
        """建立数据库连接"""
        try:
            self.connection = pymysql.connect(
                host=self.db_config.get("host"),
                user=self.db_config.get("user"),
                password=self.db_config.get("password"),
                database=self.db_config.get("database"),
                port=self.db_config.get("port", 3306),
                charset="utf8mb4"
            )
            self.logger.info(f"数据库连接成功: {self.db_config.get('host')}:{self.db_config.get('port')}/{self.db_config.get('database')}")
            return True
        except Exception as e:
            self.logger.error(f"数据库连接失败: {str(e)}")
            return False

    def execute_query(self, sql: str, params: Tuple = None) -> Optional[List[Dict]]:
        """执行查询并返回字典格式结果"""
        if not self.connection:
            if not self.connect():
                return None
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, params or ())
                result = cursor.fetchall()
                self.logger.debug(f"执行查询成功，影响行数: {cursor.rowcount}")
                return result
        except Exception as e:
            self.logger.error(f"执行查询失败: {str(e)} | SQL: {sql}")
            return None

    def execute_update(self, sql: str, params: Tuple = None) -> int:
        """执行更新操作（INSERT/UPDATE/DELETE）"""
        if not self.connection:
            if not self.connect():
                return -1
        try:
            with self.connection.cursor() as cursor:
                affected_rows = cursor.execute(sql, params or ())
                self.connection.commit()
                self.logger.debug(f"执行更新成功，影响行数: {affected_rows} | SQL: {sql}")
                return affected_rows
        except Exception as e:
            self.connection.rollback()
            self.logger.error(f"执行更新失败: {str(e)} | SQL: {sql}")
            return -1

    def close(self):
        """关闭数据库连接"""
        if self.connection and self.connection.open:
            self.connection.close()
            self.logger.info("数据库连接已关闭")
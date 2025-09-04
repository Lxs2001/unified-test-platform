 
import re
import random
import string
import logging
from datetime import datetime, timedelta

class FunHelper:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def generate_random_string(self, length: int = 8, chars: str = string.ascii_letters + string.digits) -> str:
        """生成随机字符串"""
        return "".join(random.choice(chars) for _ in range(length))

    def convert_str_to_datetime(self, date_str: str, format: str = "%Y-%m-%d %H:%M:%S") -> datetime:
        """字符串转 datetime 对象"""
        try:
            return datetime.strptime(date_str, format)
        except Exception as e:
            self.logger.error(f"字符串转日期失败: {str(e)} | 输入: {date_str}, 格式: {format}")
            return datetime.now()

    def extract_numbers(self, text: str) -> List[int]:
        """从文本中提取所有数字"""
        return [int(num) for num in re.findall(r"\d+", text)]

    def deep_merge_dict(self, dict1: Dict, dict2: Dict) -> Dict:
        """深度合并两个字典"""
        result = dict1.copy()
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.deep_merge_dict(result[key], value)
            else:
                result[key] = value
        return result

    def retry(self, func: callable, max_retries: int = 3, exceptions: tuple = (Exception,), delay: int = 1):
        """重试装饰器：捕获异常时重试"""
        def wrapper(*args, **kwargs):
            attempts = 0
            while attempts < max_retries:
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    attempts += 1
                    self.logger.warning(f"执行失败，重试 {attempts}/{max_retries}: {str(e)}")
                    if attempts < max_retries:
                        time.sleep(delay)
                    else:
                        raise
            return None
        return wrapper
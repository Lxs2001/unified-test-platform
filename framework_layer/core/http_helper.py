 
import requests
import logging
from typing import Dict, Any, Optional, Tuple

class HTTPHelper:
    def __init__(self, base_url: str = None, headers: Dict = None):
        """初始化HTTP客户端，支持基础URL和默认头"""
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update(headers or {})
        self.logger = logging.getLogger(__name__)

    def get(self, endpoint: str, params: Dict = None, headers: Dict = None) -> requests.Response:
        """发送GET请求"""
        url = self._build_url(endpoint)
        try:
            response = self.session.get(url, params=params, headers=headers)
            self._log_request("GET", url, params, response)
            return response
        except Exception as e:
            self.logger.error(f"GET请求失败: {str(e)} | URL: {url}, 参数: {params}")
            raise

    def post(self, endpoint: str, json: Dict = None, data: Any = None, headers: Dict = None) -> requests.Response:
        """发送POST请求"""
        url = self._build_url(endpoint)
        try:
            response = self.session.post(url, json=json, data=data, headers=headers)
            self._log_request("POST", url, json or data, response)
            return response
        except Exception as e:
            self.logger.error(f"POST请求失败: {str(e)} | URL: {url}, 数据: {json or data}")
            raise

    def _build_url(self, endpoint: str) -> str:
        """拼接基础URL和端点"""
        if self.base_url:
            return f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        return endpoint

    def _log_request(self, method: str, url: str, data: Any, response: requests.Response):
        """记录请求与响应日志"""
        self.logger.debug(f"[{method}] {url} | 数据: {data}")
        self.logger.debug(f"响应: 状态码 {response.status_code}, 内容 {response.text[:100]}...")
        if response.status_code >= 400:
            self.logger.warning(f"请求异常: [{method}] {url} 状态码 {response.status_code}, 响应: {response.text}")
 
import requests
import json
from typing import Dict, Any, Optional, Tuple
import logging
from urllib.parse import urlencode, urlparse

class HTTPHelper:
    """HTTP请求助手类，简化HTTP操作"""
    
    def __init__(self, base_url: str = '', timeout: int = 30):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = logging.getLogger(__name__)
        
        # 默认请求头
        self.session.headers.update({
            'User-Agent': 'UnifiedTestPlatform/1.0',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
    
    def set_headers(self, headers: Dict[str, str]):
        """设置请求头"""
        self.session.headers.update(headers)
    
    def set_auth(self, auth_type: str, credentials: Any):
        """设置认证信息"""
        if auth_type == 'basic':
            self.session.auth = credentials
        elif auth_type == 'bearer':
            self.session.headers['Authorization'] = f'Bearer {credentials}'
        elif auth_type == 'token':
            self.session.headers['Authorization'] = f'Token {credentials}'
    
    def request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """发送HTTP请求"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}" if self.base_url else endpoint
        
        try:
            response = self.session.request(
                method=method.upper(),
                url=url,
                timeout=self.timeout,
                **kwargs
            )
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            self.logger.error(f"HTTP request failed: {e}")
            raise
    
    def get(self, endpoint: str, params: Dict[str, Any] = None, **kwargs) -> Optional[Dict[str, Any]]:
        """发送GET请求"""
        response = self.request('GET', endpoint, params=params, **kwargs)
        return self._parse_response(response)
    
    def post(self, endpoint: str, data: Any = None, json_data: Any = None, **kwargs) -> Optional[Dict[str, Any]]:
        """发送POST请求"""
        response = self.request('POST', endpoint, data=data, json=json_data, **kwargs)
        return self._parse_response(response)
    
    def put(self, endpoint: str, data: Any = None, json_data: Any = None, **kwargs) -> Optional[Dict[str, Any]]:
        """发送PUT请求"""
        response = self.request('PUT', endpoint, data=data, json=json_data, **kwargs)
        return self._parse_response(response)
    
    def delete(self, endpoint: str, **kwargs) -> Optional[Dict[str, Any]]:
        """发送DELETE请求"""
        response = self.request('DELETE', endpoint, **kwargs)
        return self._parse_response(response)
    
    def _parse_response(self, response: requests.Response) -> Optional[Dict[str, Any]]:
        """解析响应"""
        if response.status_code == 204:  # No Content
            return None
        
        content_type = response.headers.get('content-type', '')
        if 'application/json' in content_type:
            return response.json()
        elif 'text/' in content_type:
            return {'text': response.text}
        else:
            return {'content': response.content}
    
    def download_file(self, url: str, file_path: str, chunk_size: int = 8192) -> bool:
        """下载文件"""
        try:
            response = self.session.get(url, stream=True)
            response.raise_for_status()
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
            
            self.logger.info(f"File downloaded: {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"File download failed: {e}")
            return False
    
    def upload_file(self, endpoint: str, file_path: str, field_name: str = 'file') -> Optional[Dict[str, Any]]:
        """上传文件"""
        try:
            with open(file_path, 'rb') as f:
                files = {field_name: f}
                response = self.request('POST', endpoint, files=files)
                return self._parse_response(response)
        except Exception as e:
            self.logger.error(f"File upload failed: {e}")
            return None
    
    def set_proxy(self, proxy_url: str):
        """设置代理"""
        self.session.proxies = {
            'http': proxy_url,
            'https': proxy_url
        }
    
    def clear_cookies(self):
        """清除cookies"""
        self.session.cookies.clear()
    
    def get_response_info(self, response: requests.Response) -> Dict[str, Any]:
        """获取响应详细信息"""
        return {
            'status_code': response.status_code,
            'headers': dict(response.headers),
            'cookies': dict(response.cookies),
            'elapsed': response.elapsed.total_seconds(),
            'url': response.url,
            'history': [resp.url for resp in response.history]
        }
    
    def health_check(self, endpoint: str = '/health') -> Tuple[bool, Dict[str, Any]]:
        """健康检查"""
        try:
            response = self.request('GET', endpoint)
            info = self.get_response_info(response)
            return True, info
        except Exception as e:
            self.logger.warning(f"Health check failed: {e}")
            return False, {'error': str(e)}
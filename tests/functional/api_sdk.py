 
#!/usr/bin/env python3
"""
API SDK功能测试模块
测试RESTful API和SDK接口的功能性
"""

import unittest
import requests
import json
from typing import Dict, Any, Optional
import logging
from datetime import datetime

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class APISDKTest(unittest.TestCase):
    """API SDK功能测试类"""
    
    BASE_URL = "https://api.example.com/v1"
    TIMEOUT = 30
    
    def setUp(self):
        """测试前准备"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'APISDKTest/1.0',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        # 测试数据
        self.test_user = {
            'username': f'testuser_{datetime.now().strftime("%H%M%S")}',
            'email': f'test{datetime.now().strftime("%H%M%S")}@example.com',
            'password': 'TestPassword123!'
        }
        
        self.auth_token = None
    
    def tearDown(self):
        """测试后清理"""
        self.session.close()
    
    def test_api_health_check(self):
        """测试API健康检查接口"""
        response = self.session.get(f"{self.BASE_URL}/health", timeout=self.TIMEOUT)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('status', data)
        self.assertEqual(data['status'], 'healthy')
        logger.info("API健康检查测试通过")
    
    def test_user_registration(self):
        """测试用户注册接口"""
        response = self.session.post(
            f"{self.BASE_URL}/users/register",
            json=self.test_user,
            timeout=self.TIMEOUT
        )
        
        self.assertEqual(response.status_code, 201)
        
        data = response.json()
        self.assertIn('user_id', data)
        self.assertIn('username', data)
        self.assertEqual(data['username'], self.test_user['username'])
        logger.info(f"用户注册测试通过，用户ID: {data['user_id']}")
    
    def test_user_login(self):
        """测试用户登录接口"""
        # 先注册用户
        self.test_user_registration()
        
        login_data = {
            'username': self.test_user['username'],
            'password': self.test_user['password']
        }
        
        response = self.session.post(
            f"{self.BASE_URL}/auth/login",
            json=login_data,
            timeout=self.TIMEOUT
        )
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('access_token', data)
        self.assertIn('token_type', data)
        self.assertEqual(data['token_type'], 'bearer')
        
        self.auth_token = data['access_token']
        self.session.headers['Authorization'] = f'Bearer {self.auth_token}'
        logger.info("用户登录测试通过")
    
    def test_get_user_profile(self):
        """测试获取用户资料接口"""
        # 先登录获取token
        self.test_user_login()
        
        response = self.session.get(
            f"{self.BASE_URL}/users/profile",
            timeout=self.TIMEOUT
        )
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('username', data)
        self.assertIn('email', data)
        self.assertEqual(data['username'], self.test_user['username'])
        logger.info("获取用户资料测试通过")
    
    def test_update_user_profile(self):
        """测试更新用户资料接口"""
        self.test_user_login()
        
        update_data = {
            'display_name': 'Test User',
            'bio': 'This is a test user profile'
        }
        
        response = self.session.put(
            f"{self.BASE_URL}/users/profile",
            json=update_data,
            timeout=self.TIMEOUT
        )
        
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data['display_name'], update_data['display_name'])
        self.assertEqual(data['bio'], update_data['bio'])
        logger.info("更新用户资料测试通过")
    
    def test_create_and_get_resource(self):
        """测试资源创建和获取接口"""
        self.test_user_login()
        
        # 创建资源
        resource_data = {
            'title': 'Test Resource',
            'content': 'This is a test resource content',
            'tags': ['test', 'api', 'sdk']
        }
        
        create_response = self.session.post(
            f"{self.BASE_URL}/resources",
            json=resource_data,
            timeout=self.TIMEOUT
        )
        
        self.assertEqual(create_response.status_code, 201)
        created_resource = create_response.json()
        resource_id = created_resource['id']
        
        # 获取资源
        get_response = self.session.get(
            f"{self.BASE_URL}/resources/{resource_id}",
            timeout=self.TIMEOUT
        )
        
        self.assertEqual(get_response.status_code, 200)
        retrieved_resource = get_response.json()
        
        self.assertEqual(retrieved_resource['title'], resource_data['title'])
        self.assertEqual(retrieved_resource['content'], resource_data['content'])
        logger.info(f"资源创建和获取测试通过，资源ID: {resource_id}")
    
    def test_rate_limiting(self):
        """测试API速率限制"""
        self.test_user_login()
        
        # 快速发送多个请求测试速率限制
        for i in range(5):
            response = self.session.get(
                f"{self.BASE_URL}/users/profile",
                timeout=self.TIMEOUT
            )
            
            if response.status_code == 429:  # Too Many Requests
                self.assertIn('Retry-After', response.headers)
                logger.warning("速率限制触发，测试通过")
                return
        
        logger.info("速率限制测试通过（未触发限制）")
    
    def test_error_handling(self):
        """测试错误处理"""
        # 测试无效端点
        response = self.session.get(
            f"{self.BASE_URL}/invalid-endpoint",
            timeout=self.TIMEOUT
        )
        self.assertEqual(response.status_code, 404)
        
        # 测试无效JSON
        response = self.session.post(
            f"{self.BASE_URL}/users/register",
            data="invalid json",
            timeout=self.TIMEOUT
        )
        self.assertEqual(response.status_code, 400)
        
        logger.info("错误处理测试通过")

class SDKClient:
    """SDK客户端类（模拟SDK功能）"""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SDKClient/1.0',
            'Content-Type': 'application/json'
        })
        
        if api_key:
            self.session.headers['Authorization'] = f'Bearer {api_key}'
    
    def get_user(self, user_id: str) -> Dict[str, Any]:
        """获取用户信息"""
        response = self.session.get(f"{self.base_url}/users/{user_id}")
        response.raise_for_status()
        return response.json()
    
    def create_resource(self, title: str, content: str, tags: list = None) -> Dict[str, Any]:
        """创建资源"""
        data = {'title': title, 'content': content}
        if tags:
            data['tags'] = tags
        
        response = self.session.post(f"{self.base_url}/resources", json=data)
        response.raise_for_status()
        return response.json()
    
    def search_resources(self, query: str, limit: int = 10) -> Dict[str, Any]:
        """搜索资源"""
        params = {'q': query, 'limit': limit}
        response = self.session.get(f"{self.base_url}/resources/search", params=params)
        response.raise_for_status()
        return response.json()

class SDKTest(unittest.TestCase):
    """SDK功能测试"""
    
    def test_sdk_initialization(self):
        """测试SDK初始化"""
        sdk = SDKClient("https://api.example.com/v1", "test-api-key")
        self.assertEqual(sdk.base_url, "https://api.example.com/v1")
        self.assertEqual(sdk.session.headers['Authorization'], 'Bearer test-api-key')
    
    def test_sdk_methods(self):
        """测试SDK方法"""
        # 这里可以使用Mock来测试SDK方法
        # 实际项目中应该使用真实的API调用或Mock服务器
        sdk = SDKClient("https://api.example.com/v1")
        
        # 测试方法存在性
        self.assertTrue(hasattr(sdk, 'get_user'))
        self.assertTrue(hasattr(sdk, 'create_resource'))
        self.assertTrue(hasattr(sdk, 'search_resources'))

if __name__ == "__main__":
    # 运行测试
    unittest.main(verbosity=2)
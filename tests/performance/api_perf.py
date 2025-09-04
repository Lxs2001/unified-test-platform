 
#!/usr/bin/env python3
"""
API性能测试模块
用于测试RESTful API的性能指标，包括响应时间、吞吐量、并发能力等
"""

import time
import requests
import asyncio
import aiohttp
import statistics
from typing import Dict, List, Any, Optional, Tuple
import json
import logging
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import matplotlib.pyplot as plt
import numpy as np

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class APIPerformanceTester:
    """API性能测试器"""
    
    def __init__(self, base_url: str, timeout: int = 30):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'APIPerformanceTester/1.0',
            'Content-Type': 'application/json'
        })
    
    def measure_response_time(self, endpoint: str, method: str = 'GET', 
                            payload: Optional[Dict] = None, 
                            iterations: int = 10) -> Dict[str, Any]:
        """
        测量API响应时间
        
        Args:
            endpoint: API端点
            method: HTTP方法
            payload: 请求负载
            iterations: 测试迭代次数
        
        Returns:
            性能测试结果
        """
        response_times = []
        status_codes = []
        errors = []
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        for i in range(iterations):
            try:
                start_time = time.time()
                
                if method.upper() == 'GET':
                    response = self.session.get(url, timeout=self.timeout)
                elif method.upper() == 'POST':
                    response = self.session.post(url, json=payload, timeout=self.timeout)
                elif method.upper() == 'PUT':
                    response = self.session.put(url, json=payload, timeout=self.timeout)
                elif method.upper() == 'DELETE':
                    response = self.session.delete(url, timeout=self.timeout)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                end_time = time.time()
                response_time = (end_time - start_time) * 1000  # 转换为毫秒
                
                response_times.append(response_time)
                status_codes.append(response.status_code)
                
                logger.debug(f"Request {i+1}/{iterations}: {response_time:.2f}ms - Status: {response.status_code}")
                
            except requests.exceptions.RequestException as e:
                errors.append(str(e))
                logger.warning(f"Request {i+1}/{iterations} failed: {e}")
        
        return self._analyze_performance(response_times, status_codes, errors)
    
    def _analyze_performance(self, response_times: List[float], 
                           status_codes: List[int], errors: List[str]) -> Dict[str, Any]:
        """分析性能数据"""
        if not response_times:
            return {
                'success': False,
                'error': 'No successful requests',
                'errors': errors
            }
        
        return {
            'success': True,
            'total_requests': len(response_times) + len(errors),
            'successful_requests': len(response_times),
            'failed_requests': len(errors),
            'errors': errors,
            'response_times_ms': response_times,
            'status_codes': status_codes,
            'stats': {
                'min': min(response_times),
                'max': max(response_times),
                'mean': statistics.mean(response_times),
                'median': statistics.median(response_times),
                'p90': np.percentile(response_times, 90),
                'p95': np.percentile(response_times, 95),
                'p99': np.percentile(response_times, 99),
                'std_dev': statistics.stdev(response_times) if len(response_times) > 1 else 0
            },
            'throughput': len(response_times) / (sum(response_times) / 1000) if response_times else 0
        }
    
    def concurrent_test(self, endpoint: str, method: str = 'GET',
                       payload: Optional[Dict] = None,
                       concurrent_users: int = 10,
                       requests_per_user: int = 10) -> Dict[str, Any]:
        """
        并发性能测试
        
        Args:
            endpoint: API端点
            method: HTTP方法
            payload: 请求负载
            concurrent_users: 并发用户数
            requests_per_user: 每个用户的请求数
        
        Returns:
            并发测试结果
        """
        def user_task(user_id: int):
            user_times = []
            user_errors = []
            
            for i in range(requests_per_user):
                try:
                    start_time = time.time()
                    
                    if method.upper() == 'GET':
                        response = requests.get(url, timeout=self.timeout)
                    elif method.upper() == 'POST':
                        response = requests.post(url, json=payload, timeout=self.timeout)
                    else:
                        raise ValueError(f"Unsupported method for concurrent test: {method}")
                    
                    end_time = time.time()
                    response_time = (end_time - start_time) * 1000
                    user_times.append(response_time)
                    
                except Exception as e:
                    user_errors.append(str(e))
            
            return user_times, user_errors
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        all_times = []
        all_errors = []
        
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = [executor.submit(user_task, i) for i in range(concurrent_users)]
            for future in futures:
                user_times, user_errors = future.result()
                all_times.extend(user_times)
                all_errors.extend(user_errors)
        
        return self._analyze_performance(all_times, [], all_errors)
    
    async def async_load_test(self, endpoint: str, method: str = 'GET',
                            payload: Optional[Dict] = None,
                            total_requests: int = 100,
                            concurrency: int = 10) -> Dict[str, Any]:
        """
        异步负载测试
        
        Args:
            endpoint: API端点
            method: HTTP方法
            payload: 请求负载
            total_requests: 总请求数
            concurrency: 并发数
        
        Returns:
            负载测试结果
        """
        response_times = []
        errors = []
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        async def make_request(session, request_id):
            try:
                start_time = time.time()
                
                if method.upper() == 'GET':
                    async with session.get(url) as response:
                        await response.text()
                elif method.upper() == 'POST':
                    async with session.post(url, json=payload) as response:
                        await response.text()
                
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                response_times.append(response_time)
                
            except Exception as e:
                errors.append(str(e))
        
        connector = aiohttp.TCPConnector(limit=concurrency)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = []
            for i in range(total_requests):
                task = asyncio.create_task(make_request(session, i))
                tasks.append(task)
            
            await asyncio.gather(*tasks)
        
        return self._analyze_performance(response_times, [], errors)
    
    def endurance_test(self, endpoint: str, method: str = 'GET',
                      payload: Optional[Dict] = None,
                      duration: int = 300,  # 5分钟
                      request_interval: float = 1.0) -> Dict[str, Any]:
        """
        耐久性测试（长时间运行测试）
        
        Args:
            endpoint: API端点
            method: HTTP方法
            payload: 请求负载
            duration: 测试持续时间（秒）
            request_interval: 请求间隔（秒）
        
        Returns:
            耐久性测试结果
        """
        response_times = []
        errors = []
        start_time = time.time()
        request_count = 0
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        while time.time() - start_time < duration:
            try:
                request_start = time.time()
                
                if method.upper() == 'GET':
                    response = self.session.get(url, timeout=self.timeout)
                elif method.upper() == 'POST':
                    response = self.session.post(url, json=payload, timeout=self.timeout)
                
                request_end = time.time()
                response_time = (request_end - request_start) * 1000
                response_times.append(response_time)
                
                request_count += 1
                logger.info(f"Endurance test - Request {request_count}: {response_time:.2f}ms")
                
            except Exception as e:
                errors.append(str(e))
                logger.warning(f"Endurance test request failed: {e}")
            
            time.sleep(request_interval)
        
        results = self._analyze_performance(response_times, [], errors)
        results['total_duration_seconds'] = time.time() - start_time
        results['requests_per_second'] = request_count / (time.time() - start_time)
        
        return results
    
    def generate_performance_report(self, test_results: Dict[str, Any], 
                                  test_name: str) -> Dict[str, Any]:
        """生成性能测试报告"""
        report = {
            'test_name': test_name,
            'timestamp': datetime.now().isoformat(),
            'base_url': self.base_url,
            'test_results': test_results,
            'summary': {
                'is_acceptable': test_results['stats']['p95'] < 1000,  # P95响应时间小于1秒
                'recommendations': self._generate_recommendations(test_results)
            }
        }
        
        return report
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """生成性能优化建议"""
        recommendations = []
        stats = results['stats']
        
        if stats['p95'] > 1000:  # P95响应时间大于1秒
            recommendations.append("优化API响应时间，P95响应时间超过1秒")
        
        if stats['std_dev'] > stats['mean'] * 0.5:  # 标准差大于均值的一半
            recommendations.append("响应时间波动较大，建议检查资源分配和负载均衡")
        
        if results['failed_requests'] > 0:
            recommendations.append(f"存在{results['failed_requests']}个失败请求，需要检查API稳定性")
        
        return recommendations
    
    def plot_performance_graph(self, response_times: List[float], 
                             output_file: str = 'performance_graph.png'):
        """绘制性能图表"""
        plt.figure(figsize=(12, 6))
        
        # 响应时间分布图
        plt.subplot(1, 2, 1)
        plt.hist(response_times, bins=30, alpha=0.7, color='blue')
        plt.xlabel('Response Time (ms)')
        plt.ylabel('Frequency')
        plt.title('Response Time Distribution')
        plt.grid(True, alpha=0.3)
        
        # 时间序列图
        plt.subplot(1, 2, 2)
        plt.plot(range(len(response_times)), response_times, 'o-', alpha=0.7)
        plt.xlabel('Request Number')
        plt.ylabel('Response Time (ms)')
        plt.title('Response Time Over Time')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Performance graph saved to {output_file}")

# 示例使用
def main():
    """主函数示例"""
    # 创建性能测试器实例
    tester = APIPerformanceTester('https://api.example.com/v1')
    
    # 测试单个端点的响应时间
    print("Testing /health endpoint...")
    health_results = tester.measure_response_time('/health', iterations=20)
    print(f"Health endpoint performance: {health_results['stats']}")
    
    # 测试并发性能
    print("\nTesting concurrent access to /users endpoint...")
    concurrent_results = tester.concurrent_test('/users', concurrent_users=5, requests_per_user=10)
    print(f"Concurrent test results: {concurrent_results['stats']}")
    
    # 异步负载测试
    print("\nRunning async load test...")
    async def run_async_test():
        load_results = await tester.async_load_test('/data', total_requests=50, concurrency=5)
        print(f"Load test results: {load_results['stats']}")
    
    asyncio.run(run_async_test())
    
    # 生成性能报告
    report = tester.generate_performance_report(health_results, 'Health API Performance Test')
    print(f"\nPerformance Report: {json.dumps(report, indent=2)}")
    
    # 绘制性能图表
    tester.plot_performance_graph(health_results['response_times_ms'])

if __name__ == "__main__":
    main()
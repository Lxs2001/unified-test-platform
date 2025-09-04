 
import time
import requests
import json
import logging
from typing import Dict, List

class PerfAgent:
    def __init__(self, target_url: str, sample_interval: float = 1.0):
        """初始化性能代理，收集服务性能数据"""
        self.target_url = target_url
        self.sample_interval = sample_interval
        self.metrics = []
        self.logger = logging.getLogger(__name__)

    def collect_metrics(self, duration: int) -> List[Dict]:
        """持续收集服务指标（如响应时间、状态码）"""
        end_time = time.time() + duration
        self.logger.info(f"Starting performance metrics collection for {duration} seconds.")
        
        while time.time() < end_time:
            start = time.time()
            try:
                resp = requests.get(f"{self.target_url}/health", timeout=2)
                if resp.status_code == 200:
                    metric = {
                        "timestamp": time.time(),
                        "response_time": (time.time() - start) * 1000,  # 转换为毫秒
                        "status_code": resp.status_code
                    }
                    self.metrics.append(metric)
                    self.logger.debug(f"Collected metric: {metric}.")
            except Exception as e:
                self.logger.error(f"Error collecting metrics: {str(e)}.")
            time.sleep(self.sample_interval)
        
        self.logger.info("Performance metrics collection completed.")
        return self.metrics

    def measure_endpoint(self, endpoint: str, method: str = "GET", params: Dict = None, num_requests: int = 10) -> Dict:
        """测量单个接口的性能（响应时间、成功率）"""
        full_url = f"{self.target_url}{endpoint}"
        self.logger.info(f"Measuring performance for {full_url}, {num_requests} requests.")
        
        response_times = []
        success_count = 0
        
        for i in range(num_requests):
            start = time.time()
            try:
                if method.upper() == "GET":
                    resp = requests.get(full_url, params=params, timeout=5)
                elif method.upper() == "POST":
                    resp = requests.post(full_url, json=params, timeout=5)
                else:
                    self.logger.warning(f"Unsupported HTTP method: {method}.")
                    continue
                
                end = time.time()
                response_time = (end - start) * 1000
                response_times.append(response_time)
                
                if resp.status_code < 400:
                    success_count += 1
                    self.logger.debug(f"Request {i+1}: success, {response_time:.2f}ms.")
                else:
                    self.logger.warning(f"Request {i+1}: failed with status {resp.status_code}.")
            except Exception as e:
                self.logger.error(f"Request {i+1} error: {str(e)}.")
        
        result = {
            "endpoint": full_url,
            "success_rate": success_count / num_requests if num_requests > 0 else 0,
            "avg_response_time": sum(response_times) / len(response_times) if response_times else 0,
            "min_response_time": min(response_times) if response_times else 0,
            "max_response_time": max(response_times) if response_times else 0
        }
        self.logger.info(f"Performance result: {result}.")
        return result
 
import psutil
import time
import requests
import json
from typing import Dict, List

class PerformanceMonitor:
    def __init__(self, target_process=None, target_url=None, sample_interval=1.0):
        """初始化性能监控器
        
        Args:
            target_process: 待监控的进程名（如"python"）
            target_url: 待监控的API URL（如"https://api.example.com"）
            sample_interval: 采样间隔（秒）
        """
        self.target_process = target_process
        self.target_url = target_url
        self.sample_interval = sample_interval
        self.metrics = []
    
    def monitor_system_resources(self, duration=10) -> List[Dict]:
        """监控系统资源（CPU、内存、磁盘）"""
        print(f"开始监控系统资源，持续 {duration} 秒...")
        end_time = time.time() + duration
        
        while time.time() < end_time:
            timestamp = time.time()
            cpu = psutil.cpu_percent(interval=0.5)
            mem = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent if os.name == 'posix' else 0
            
            self.metrics.append({
                "timestamp": timestamp,
                "cpu_percent": cpu,
                "memory_percent": mem,
                "disk_percent": disk
            })
            time.sleep(self.sample_interval)
        
        print("系统资源监控完成")
        return self.metrics
    
    def measure_api_performance(self, num_requests=10) -> Dict:
        """测量API响应性能（响应时间、成功率）"""
        if not self.target_url:
            raise ValueError("请设置target_url以测量API性能")
        
        print(f"开始测量API {self.target_url}，共 {num_requests} 次请求...")
        response_times = []
        
        for i in range(num_requests):
            start = time.time()
            try:
                response = requests.get(self.target_url)
                end = time.time()
                response_time = (end - start) * 1000  # 转换为毫秒
                response_times.append(response_time)
                print(f"请求 {i+1}: 状态码 {response.status_code}, 耗时 {response_time:.2f} ms")
            except Exception as e:
                print(f"请求 {i+1} 失败: {str(e)}")
        
        if response_times:
            return {
                "avg_ms": sum(response_times) / len(response_times),
                "min_ms": min(response_times),
                "max_ms": max(response_times),
                "all_ms": response_times
            }
        return {"error": "无成功请求"}

# 示例：监控系统和API性能
if __name__ == "__main__":
    # 监控系统资源
    sys_monitor = PerformanceMonitor(sample_interval=0.5)
    sys_metrics = sys_monitor.monitor_system_resources(duration=5)
    print(json.dumps(sys_metrics, indent=2))
    
    # 测量API性能
    api_monitor = PerformanceMonitor(target_url="https://api.example.com")
    api_perf = api_monitor.measure_api_performance(num_requests=3)
    print(json.dumps(api_perf, indent=2))
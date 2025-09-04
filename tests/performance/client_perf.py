 
#!/usr/bin/env python3
"""
客户端性能测试模块
用于测试客户端应用程序的性能指标，包括启动时间、内存使用、CPU占用等
"""

import time
import psutil
import subprocess
import threading
from typing import Dict, List, Any, Optional, Callable
import json
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import numpy as np

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ClientPerformanceMonitor:
    """客户端性能监控器"""
    
    def __init__(self, check_interval: float = 1.0):
        self.check_interval = check_interval
        self.metrics: List[Dict[str, Any]] = []
        self.monitoring = False
        self.monitor_thread = None
    
    def start_monitoring(self, process_name: Optional[str] = None, 
                       pid: Optional[int] = None):
        """
        开始监控客户端性能
        
        Args:
            process_name: 进程名称
            pid: 进程ID
        """
        if self.monitoring:
            logger.warning("Monitoring is already running")
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(process_name, pid),
            daemon=True
        )
        self.monitor_thread.start()
        logger.info("Client performance monitoring started")
    
    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("Client performance monitoring stopped")
    
    def _monitor_loop(self, process_name: Optional[str], pid: Optional[int]):
        """监控循环"""
        target_process = None
        
        # 找到目标进程
        if pid:
            try:
                target_process = psutil.Process(pid)
            except psutil.NoSuchProcess:
                logger.error(f"Process with PID {pid} not found")
                return
        elif process_name:
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name'] == process_name:
                    target_process = proc
                    break
            
            if not target_process:
                logger.error(f"Process {process_name} not found")
                return
        
        while self.monitoring:
            try:
                metrics = self._collect_metrics(target_process)
                self.metrics.append(metrics)
                logger.debug(f"Collected metrics: {metrics}")
                
                time.sleep(self.check_interval)
                
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                time.sleep(1)
    
    def _collect_metrics(self, process: psutil.Process) -> Dict[str, Any]:
        """收集性能指标"""
        try:
            with process.oneshot():
                return {
                    'timestamp': datetime.now().isoformat(),
                    'cpu_percent': process.cpu_percent(),
                    'memory_percent': process.memory_percent(),
                    'memory_rss': process.memory_info().rss,  # 字节
                    'memory_vms': process.memory_info().vms,   # 字节
                    'num_threads': process.num_threads(),
                    'num_handles': process.num_handles() if hasattr(process, 'num_handles') else 0,
                    'io_counters': process.io_counters()._asdict() if process.io_counters() else {},
                    'status': process.status()
                }
        except psutil.NoSuchProcess:
            logger.warning("Target process no longer exists")
            self.monitoring = False
            return {}
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}")
            return {}
    
    def measure_startup_time(self, command: List[str], 
                           success_criteria: Callable[[str], bool] = None) -> Dict[str, Any]:
        """
        测量应用程序启动时间
        
        Args:
            command: 启动命令
            success_criteria: 成功启动的判断标准函数
        
        Returns:
            启动时间测量结果
        """
        start_time = time.time()
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # 等待进程启动完成
        stdout, stderr = process.communicate()
        end_time = time.time()
        
        startup_time = end_time - start_time
        success = process.returncode == 0
        
        # 使用自定义成功标准
        if success_criteria:
            success = success_criteria(stdout)
        
        return {
            'startup_time_seconds': startup_time,
            'success': success,
            'return_code': process.returncode,
            'stdout': stdout,
            'stderr': stderr,
            'command': ' '.join(command)
        }
    
    def stress_test(self, command: List[str], duration: int = 300,
                  operations: List[Callable] = None) -> Dict[str, Any]:
        """
        压力测试
        
        Args:
            command: 启动命令
            duration: 测试持续时间（秒）
            operations: 测试操作列表
        
        Returns:
            压力测试结果
        """
        # 启动应用程序
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # 开始监控
        self.start_monitoring(pid=process.pid)
        start_time = time.time()
        
        # 执行测试操作
        operation_results = []
        if operations:
            for operation in operations:
                try:
                    result = operation()
                    operation_results.append({
                        'operation': operation.__name__,
                        'success': True,
                        'result': result
                    })
                except Exception as e:
                    operation_results.append({
                        'operation': operation.__name__,
                        'success': False,
                        'error': str(e)
                    })
        
        # 等待测试结束
        time.sleep(duration)
        
        # 停止监控并结束进程
        self.stop_monitoring()
        process.terminate()
        process.wait()
        
        # 分析性能数据
        performance_stats = self._analyze_performance_metrics()
        
        return {
            'duration_seconds': time.time() - start_time,
            'operation_results': operation_results,
            'performance_stats': performance_stats,
            'process_exit_code': process.returncode
        }
    
    def _analyze_performance_metrics(self) -> Dict[str, Any]:
        """分析性能指标"""
        if not self.metrics:
            return {}
        
        cpu_values = [m['cpu_percent'] for m in self.metrics if 'cpu_percent' in m]
        memory_values = [m['memory_rss'] for m in self.metrics if 'memory_rss' in m]
        
        return {
            'cpu_usage': {
                'min': min(cpu_values) if cpu_values else 0,
                'max': max(cpu_values) if cpu_values else 0,
                'mean': statistics.mean(cpu_values) if cpu_values else 0,
                'p95': np.percentile(cpu_values, 95) if cpu_values else 0
            },
            'memory_usage': {
                'min': min(memory_values) if memory_values else 0,
                'max': max(memory_values) if memory_values else 0,
                'mean': statistics.mean(memory_values) if memory_values else 0,
                'p95': np.percentile(memory_values, 95) if memory_values else 0
            },
            'total_samples': len(self.metrics)
        }
    
    def memory_leak_test(self, command: List[str], test_duration: int = 600,
                       check_interval: int = 30) -> Dict[str, Any]:
        """
        内存泄漏测试
        
        Args:
            command: 启动命令
            test_duration: 测试持续时间（秒）
            check_interval: 内存检查间隔（秒）
        
        Returns:
            内存泄漏测试结果
        """
        process = subprocess.Popen(command)
        memory_readings = []
        
        try:
            for i in range(0, test_duration, check_interval):
                time.sleep(check_interval)
                
                try:
                    proc = psutil.Process(process.pid)
                    memory_info = proc.memory_info()
                    memory_readings.append({
                        'timestamp': datetime.now().isoformat(),
                        'rss': memory_info.rss,
                        'vms': memory_info.vms
                    })
                    
                    logger.info(f"Memory reading {i//check_interval + 1}: {memory_info.rss / 1024 / 1024:.2f} MB")
                    
                except psutil.NoSuchProcess:
                    logger.error("Process terminated during memory leak test")
                    break
            
            # 分析内存增长趋势
            rss_values = [m['rss'] for m in memory_readings]
            if len(rss_values) > 1:
                # 计算内存增长斜率
                x = np.arange(len(rss_values))
                slope, _ = np.polyfit(x, rss_values, 1)
                memory_growth = slope * len(rss_values)  # 总增长量
            else:
                memory_growth = 0
            
            has_memory_leak = memory_growth > (10 * 1024 * 1024)  # 增长超过10MB
            
            return {
                'memory_readings': memory_readings,
                'memory_growth_bytes': memory_growth,
                'has_memory_leak': has_memory_leak,
                'test_duration_seconds': test_duration
            }
            
        finally:
            process.terminate()
            process.wait()
    
    def generate_performance_report(self, test_name: str, 
                                  test_results: Dict[str, Any]) -> Dict[str, Any]:
        """生成性能测试报告"""
        report = {
            'test_name': test_name,
            'timestamp': datetime.now().isoformat(),
            'test_results': test_results,
            'summary': {
                'performance_rating': self._calculate_performance_rating(test_results),
                'recommendations': self._generate_recommendations(test_results)
            }
        }
        
        return report
    
    def _calculate_performance_rating(self, results: Dict[str, Any]) -> str:
        """计算性能评分"""
        # 根据不同的测试类型计算评分
        if 'startup_time_seconds' in results:
            if results['startup_time_seconds'] < 3:
                return 'Excellent'
            elif results['startup_time_seconds'] < 5:
                return 'Good'
            elif results['startup_time_seconds'] < 10:
                return 'Fair'
            else:
                return 'Poor'
        
        return 'Unknown'
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """生成性能优化建议"""
        recommendations = []
        
        if 'startup_time_seconds' in results and results['startup_time_seconds'] > 5:
            recommendations.append("应用程序启动时间较长，建议优化启动流程")
        
        if 'performance_stats' in results:
            stats = results['performance_stats']
            if stats['cpu_usage']['p95'] > 80:
                recommendations.append("CPU使用率较高，可能需要进行性能优化")
            if stats['memory_usage']['p95'] > 500 * 1024 * 1024:  # 500MB
                recommendations.append("内存使用较高，建议检查内存管理")
        
        return recommendations
    
    def plot_performance_graphs(self, output_prefix: str = 'client_perf'):
        """绘制性能图表"""
        if not self.metrics:
            logger.warning("No metrics data to plot")
            return
        
        # CPU使用率图表
        timestamps = [m['timestamp'] for m in self.metrics]
        cpu_usage = [m['cpu_percent'] for m in self.metrics]
        memory_usage = [m['memory_rss'] / 1024 / 1024 for m in self.metrics]  # 转换为MB
        
        plt.figure(figsize=(15, 10))
        
        # CPU使用率
        plt.subplot(2, 2, 1)
        plt.plot(timestamps, cpu_usage, 'b-', alpha=0.7)
        plt.xlabel('Time')
        plt.ylabel('CPU Usage (%)')
        plt.title('CPU Usage Over Time')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        # 内存使用
        plt.subplot(2, 2, 2)
        plt.plot(timestamps, memory_usage, 'r-', alpha=0.7)
        plt.xlabel('Time')
        plt.ylabel('Memory Usage (MB)')
        plt.title('Memory Usage Over Time')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        # CPU分布直方图
        plt.subplot(2, 2, 3)
        plt.hist(cpu_usage, bins=30, alpha=0.7, color='blue')
        plt.xlabel('CPU Usage (%)')
        plt.ylabel('Frequency')
        plt.title('CPU Usage Distribution')
        plt.grid(True, alpha=0.3)
        
        # 内存分布直方图
        plt.subplot(2, 2, 4)
        plt.hist(memory_usage, bins=30, alpha=0.7, color='red')
        plt.xlabel('Memory Usage (MB)')
        plt.ylabel('Frequency')
        plt.title('Memory Usage Distribution')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{output_prefix}_graphs.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Performance graphs saved to {output_prefix}_graphs.png")

# 示例使用
def main():
    """主函数示例"""
    monitor = ClientPerformanceMonitor(check_interval=0.5)
    
    # 测试应用程序启动时间
    print("Testing application startup time...")
    startup_results = monitor.measure_startup_time(
        ['python', '-c', 'import time; time.sleep(2); print("App started")'],
        lambda stdout: "App started" in stdout
    )
    print(f"Startup time: {startup_results['startup_time_seconds']:.2f} seconds")
    
    # 内存泄漏测试
    print("\nTesting for memory leaks...")
    memory_test_results = monitor.memory_leak_test(
        ['python', '-c', 'import time; time.sleep(10)'],
        test_duration=30,
        check_interval=5
    )
    print(f"Memory growth: {memory_test_results['memory_growth_bytes'] / 1024 / 1024:.2f} MB")
    
    # 生成性能报告
    report = monitor.generate_performance_report(
        'Client Performance Test',
        {
            'startup_time': startup_results,
            'memory_test': memory_test_results
        }
    )
    print(f"\nPerformance Report: {json.dumps(report, indent=2)}")

if __name__ == "__main__":
    main()
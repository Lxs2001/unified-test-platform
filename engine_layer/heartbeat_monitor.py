 
import requests
import time
import logging
from concurrent.futures import ThreadPoolExecutor

class HeartbeatMonitor:
    def __init__(self, check_interval: int = 30):
        """初始化心跳监控器，检测服务存活状态"""
        self.check_interval = check_interval
        self.targets = []
        self.logger = logging.getLogger(__name__)

    def add_target(self, name: str, url: str, timeout: int = 10):
        """添加待监控的服务（如Selenium Grid、测试API）"""
        self.targets.append({
            "name": name,
            "url": url,
            "timeout": timeout,
            "last_status": None,
            "last_check": None
        })
        self.logger.info(f"Added heartbeat target: {name} ({url}).")

    def start_monitoring(self, duration: int = None):
        """启动心跳监控（持续或限时）"""
        end_time = time.time() + duration if duration else float('inf')
        self.logger.info("Heartbeat monitoring started.")
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            while time.time() < end_time:
                for target in self.targets:
                    executor.submit(self._check_target, target)
                time.sleep(self.check_interval)

    def _check_target(self, target):
        """检测单个服务的存活状态"""
        start_time = time.time()
        is_alive = False
        try:
            response = requests.get(target["url"], timeout=target["timeout"])
            is_alive = response.status_code == 200
        except Exception as e:
            self.logger.error(f"Error checking {target['name']}: {str(e)}")
        
        elapsed = time.time() - start_time
        status_changed = target["last_status"] != is_alive
        
        if status_changed:
            status_str = "UP" if is_alive else "DOWN"
            self.logger.warning(f"Status changed: {target['name']} is {status_str} (took {elapsed:.2f}s).")
        else:
            self.logger.debug(f"{target['name']} is {'UP' if is_alive else 'DOWN'} (took {elapsed:.2f}s).")
        
        target["last_status"] = is_alive
        target["last_check"] = time.time()
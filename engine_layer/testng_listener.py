 
import logging
from typing import Callable, Dict, Any

class TestNGListener:
    def __init__(self):
        """初始化TestNG监听器，捕获测试生命周期事件"""
        self.listeners = {
            "on_test_start": [],
            "on_test_success": [],
            "on_test_failure": [],
            "on_suite_start": [],
            "on_suite_finish": []
        }
        self.logger = logging.getLogger(__name__)

    def register_listener(self, event_type: str, callback: Callable):
        """注册事件回调（如测试开始、失败等）"""
        if event_type in self.listeners:
            self.listeners[event_type].append(callback)
            self.logger.info(f"Registered listener for event: {event_type}.")
        else:
            self.logger.warning(f"Unsupported event type: {event_type}.")

    def notify(self, event_type: str, data: Dict):
        """触发事件，通知所有注册的回调"""
        if event_type in self.listeners:
            self.logger.debug(f"Notifying event: {event_type}, data: {data}.")
            for callback in self.listeners[event_type]:
                try:
                    callback(data)
                except Exception as e:
                    self.logger.error(f"Error in {event_type} callback: {str(e)}.")
        else:
            self.logger.warning(f"Unknown event type: {event_type}.")

# 示例用法（需结合TestNG的Python绑定使用）
if __name__ == "__main__":
    listener = TestNGListener()
    
    def on_test_start(data):
        print(f"Test started: {data.get('test_name', 'Unknown Test')}")
    
    listener.register_listener("on_test_start", on_test_start)
    listener.notify("on_test_start", {"test_name": "SampleUITest"})
 
import requests
import json
import logging
from typing import Dict, List, Optional

class SeleniumGrid:
    def __init__(self, hub_url: str):
        """初始化Selenium Grid管理，分配/释放测试会话"""
        self.hub_url = hub_url
        self.console_url = f"{hub_url}/grid/console"
        self.session_url = f"{hub_url}/wd/hub/session"
        self.logger = logging.getLogger(__name__)

    def get_grid_status(self) -> Dict:
        """查询Grid整体状态"""
        try:
            resp = requests.get(self.console_url)
            resp.raise_for_status()
            self.logger.info("Grid status checked (basic availability).")
            return {"status": "available"}
        except Exception as e:
            self.logger.error(f"Error checking Grid status: {str(e)}.")
            return {"status": "unavailable", "error": str(e)}

    def create_session(self, capabilities: Dict) -> Optional[str]:
        """创建Grid测试会话（分配节点）"""
        try:
            resp = requests.post(
                self.session_url,
                json={"desiredCapabilities": capabilities}
            )
            resp.raise_for_status()
            session_id = resp.json().get("sessionId")
            self.logger.info(f"Created Grid session: {session_id}.")
            return session_id
        except Exception as e:
            self.logger.error(f"Error creating Grid session: {str(e)}.")
            return None

    def delete_session(self, session_id: str) -> bool:
        """销毁Grid测试会话（释放节点）"""
        if not session_id:
            return False
        
        try:
            resp = requests.delete(f"{self.session_url}/{session_id}")
            resp.raise_for_status()
            self.logger.info(f"Deleted Grid session: {session_id}.")
            return True
        except Exception as e:
            self.logger.error(f"Error deleting Grid session {session_id}: {str(e)}.")
            return False
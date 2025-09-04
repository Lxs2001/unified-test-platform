 
import jenkins
import logging
from typing import Dict, Optional

class JenkinsScheduler:
    def __init__(self, jenkins_url: str, username: str, api_token: str):
        """初始化Jenkins调度器，触发/查询构建"""
        self.server = jenkins.Jenkins(
            jenkins_url,
            username=username,
            password=api_token
        )
        self.logger = logging.getLogger(__name__)

    def get_job_info(self, job_name: str) -> Dict:
        """获取Jenkins任务信息"""
        try:
            return self.server.get_job_info(job_name)
        except Exception as e:
            self.logger.error(f"Error getting job {job_name} info: {str(e)}")
            return {}

    def build_job(self, job_name: str, params: Dict = None) -> int:
        """触发Jenkins任务构建（支持参数化）"""
        try:
            if params:
                build_number = self.server.build_job(job_name, params)
            else:
                build_number = self.server.build_job(job_name)
            self.logger.info(f"Triggered build for {job_name}, number: {build_number}.")
            return build_number
        except Exception as e:
            self.logger.error(f"Error triggering build for {job_name}: {str(e)}")
            return -1

    def get_build_result(self, job_name: str, build_number: int) -> Optional[str]:
        """查询Jenkins构建结果（SUCCESS/FAILURE等）"""
        try:
            build_info = self.server.get_build_info(job_name, build_number)
            return build_info.get("result")
        except Exception as e:
            self.logger.error(f"Error getting result for {job_name}#{build_number}: {str(e)}")
            return None
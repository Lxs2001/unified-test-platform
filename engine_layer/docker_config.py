 
import docker
import logging
from typing import Dict, List, Optional

class DockerConfig:
    def __init__(self):
        """初始化Docker客户端，管理测试容器生命周期"""
        self.client = docker.from_env()
        self.logger = logging.getLogger(__name__)

    def list_containers(self, filter_labels: Dict = None) -> List[docker.models.containers.Container]:
        """列出带指定标签的容器"""
        filters = {"label": [f"{k}={v}" for k, v in filter_labels.items()]} if filter_labels else {}
        containers = self.client.containers.list(filters=filters)
        self.logger.info(f"Found {len(containers)} containers matching filters.")
        return containers

    def start_container(self, container_id: str) -> bool:
        """启动指定ID的容器"""
        try:
            container = self.client.containers.get(container_id)
            container.start()
            self.logger.info(f"Container {container_id} started successfully.")
            return True
        except docker.errors.NotFound:
            self.logger.error(f"Container {container_id} not found.")
            return False
        except Exception as e:
            self.logger.error(f"Error starting container {container_id}: {str(e)}")
            return False

    def run_test_container(self, image: str, command: str, labels: Dict = None) -> str:
        """启动测试专用容器（如Selenium节点）"""
        try:
            container = self.client.containers.run(
                image=image,
                command=command,
                detach=True,
                labels=labels
            )
            self.logger.info(f"Started test container (image: {image}, ID: {container.id}).")
            return container.id
        except Exception as e:
            self.logger.error(f"Error running test container (image: {image}): {str(e)}")
            return ""
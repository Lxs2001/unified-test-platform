 
from flask import Flask, request, jsonify
import threading
import logging

class MockServer:
    def __init__(self, port: int = 5000):
        """初始化Mock服务，模拟第三方依赖接口"""
        self.app = Flask(__name__)
        self.port = port
        self.routes = {}  # 存储 {method_path: response}
        self.server_thread = None
        self.running = False
        self.logger = logging.getLogger(__name__)

        # 注册通用路由，捕获所有请求
        @self.app.route("/", defaults={"path": ""})
        @self.app.route("/<path:path>", methods=["GET", "POST", "PUT", "DELETE"])
        def catch_all(path):
            route_key = f"{request.method}_{path}"
            if route_key in self.routes:
                response = self.routes[route_key]
                self.logger.info(f"Returning mock response for {route_key}.")
                return jsonify(response)
            self.logger.warning(f"No mock defined for {route_key}.")
            return jsonify({"error": "No mock found"}), 404

    def add_mock_route(self, method: str, path: str, response: Dict):
        """添加Mock路由及响应"""
        route_key = f"{method.upper()}_{path}"
        self.routes[route_key] = response
        self.logger.info(f"Added mock route: {route_key} -> {response}.")

    def start(self):
        """启动Mock服务"""
        if self.running:
            return
        
        self.running = True
        self.server_thread = threading.Thread(
            target=self.app.run,
            kwargs={"host": "0.0.0.0", "port": self.port, "debug": False, "use_reloader": False}
        )
        self.server_thread.daemon = True
        self.server_thread.start()
        self.logger.info(f"Mock server started on port {self.port}.")

    def stop(self):
        """停止Mock服务"""
        self.running = False
        if self.server_thread:
            self.server_thread.join(timeout=1)
        self.logger.info("Mock server stopped.")
 
import requests
import json
from typing import Dict, List

class SonarIntegration:
    def __init__(self, sonar_url, project_key, auth_token):
        """初始化SonarQube集成
        
        Args:
            sonar_url: SonarQube服务器地址（如"https://sonar.example.com"）
            project_key: 项目标识（在Sonar中配置）
            auth_token: SonarQube认证令牌
        """
        self.sonar_url = sonar_url
        self.project_key = project_key
        self.auth_token = auth_token
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {auth_token}"
        }
    
    def get_project_metrics(self) -> Dict:
        """获取项目的Sonar指标（漏洞、代码异味、覆盖率等）"""
        print(f"获取项目 {self.project_key} 的Sonar指标...")
        
        # 调用SonarQube API
        api_url = f"{self.sonar_url}/api/measures/component"
        params = {
            "component": self.project_key,
            "metricKeys": "bugs,vulnerabilities,code_smells,coverage"
        }
        
        try:
            response = requests.get(api_url, params=params, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            metrics = {}
            if "component" in data and "measures" in data["component"]:
                for measure in data["component"]["measures"]:
                    metrics[measure["metric"]] = measure["value"]
            
            return {"success": True, "metrics": metrics}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def get_issues(self) -> Dict:
        """获取项目的未解决问题（缺陷、漏洞等）"""
        print(f"获取项目 {self.project_key} 的Sonar问题...")
        
        api_url = f"{self.sonar_url}/api/issues/search"
        params = {
            "componentKeys": self.project_key,
            "statuses": "OPEN"  # 只获取未解决的问题
        }
        
        try:
            response = requests.get(api_url, params=params, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            return {"success": True, "issues": data.get("issues", [])}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}

# 示例：获取Sonar指标和问题
if __name__ == "__main__":
    sonar = SonarIntegration(
        sonar_url="https://sonar.example.com",
        project_key="my_project",
        auth_token="your_auth_token"  # 替换为实际令牌
    )
    metrics = sonar.get_project_metrics()
    print(json.dumps(metrics, indent=2))
    
    issues = sonar.get_issues()
    print(f"找到 {len(issues.get('issues', []))} 个未解决问题")
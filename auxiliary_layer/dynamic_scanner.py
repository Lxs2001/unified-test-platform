 
import subprocess
import time
import json
from typing import Dict, List

class DynamicScanner:
    def __init__(self, target_url, scan_config=None):
        """初始化动态扫描器（如OWASP ZAP）
        
        Args:
            target_url: 待扫描的目标URL
            scan_config: 扫描配置（如超时、扫描类型）
        """
        self.target_url = target_url
        self.scan_config = scan_config or {
            "scan_type": "full",
            "timeout": 3600  # 扫描超时时间（秒）
        }
    
    def run_scan(self) -> Dict:
        """执行动态扫描（调用OWASP ZAP命令行）"""
        print(f"开始对 {self.target_url} 进行动态扫描...")
        
        # 构建ZAP命令（需提前安装zap-cli并配置环境）
        cmd = [
            "zap-cli", "quick-scan", 
            "-t", str(self.scan_config["timeout"]),
            self.target_url
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate()
            return_code = process.returncode
            
            if return_code != 0:
                return {"success": False, "error": stderr}
            
            return {
                "success": True,
                "target": self.target_url,
                "scan_log": stdout,
                "vulnerabilities": self._parse_vulnerabilities(stdout)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _parse_vulnerabilities(self, scan_output) -> List[Dict]:
        """解析扫描输出中的漏洞（示例方法，需根据工具输出调整）"""
        vulnerabilities = []
        # 示例：从ZAP输出中提取高/中危漏洞数量
        if "High:" in scan_output:
            high_count = int(scan_output.split("High:")[1].split()[0])
            vulnerabilities.append({"severity": "High", "count": high_count})
        if "Medium:" in scan_output:
            medium_count = int(scan_output.split("Medium:")[1].split()[0])
            vulnerabilities.append({"severity": "Medium", "count": medium_count})
        return vulnerabilities

# 示例：运行动态扫描
if __name__ == "__main__":
    scanner = DynamicScanner(target_url="http://example.com")
    result = scanner.run_scan()
    print(json.dumps(result, indent=2))
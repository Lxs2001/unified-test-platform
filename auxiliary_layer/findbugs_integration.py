 
import subprocess
import os
from xml.etree import ElementTree as ET

class FindBugsIntegration:
    def __init__(self, java_project_dir, report_dir):
        """初始化FindBugs集成（分析Java代码）
        
        Args:
            java_project_dir: Java项目根目录
            report_dir: FindBugs报告输出目录
        """
        self.java_project_dir = java_project_dir
        self.report_dir = report_dir
        self.findbugs_cmd = "findbugs"  # 假设findbugs在PATH中
    
    def run_findbugs(self) -> Dict:
        """运行FindBugs并生成报告"""
        print(f"开始分析Java项目 {self.java_project_dir}...")
        os.makedirs(self.report_dir, exist_ok=True)
        xml_report_path = os.path.join(self.report_dir, "findbugs_report.xml")
        
        # 构建FindBugs命令
        cmd = [
            self.findbugs_cmd,
            "-textui", "-xml",  # 文本模式 + XML报告
            "-output", xml_report_path,
            self.java_project_dir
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
                "report_path": xml_report_path,
                "issues": self._parse_report(xml_report_path)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _parse_report(self, report_path) -> List[Dict]:
        """解析FindBugs的XML报告"""
        if not os.path.exists(report_path):
            return []
        
        tree = ET.parse(report_path)
        root = tree.getroot()
        issues = []
        
        for bug in root.findall(".//BugInstance"):
            issues.append({
                "type": bug.get("type"),
                "category": bug.get("category"),
                "priority": bug.get("priority"),
                "message": bug.findtext("LongMessage", "无详细信息")
            })
        return issues

# 示例：运行FindBugs分析
if __name__ == "__main__":
    findbugs = FindBugsIntegration(
        java_project_dir="./java_project",  # Java项目目录
        report_dir="./reports/findbugs"     # 报告输出目录
    )
    result = findbugs.run_findbugs()
    print(f"发现 {len(result.get('issues', []))} 个潜在问题")
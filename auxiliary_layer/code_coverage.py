
import coverage
import os
import subprocess
from pathlib import Path

class CodeCoverage:
    def __init__(self, source_dir, report_dir):
        """初始化代码覆盖率工具
        
        Args:
            source_dir: 待检测的源码目录
            report_dir: 覆盖率报告输出目录
        """
        self.source_dir = source_dir
        self.report_dir = report_dir
        self.cov = coverage.Coverage()  # 初始化coverage对象
    
    def start_collection(self):
        """开始收集代码覆盖率"""
        self.cov.start()
        print("代码覆盖率收集已启动...")
    
    def stop_collection(self):
        """停止收集并生成覆盖率报告（HTML/XML）"""
        self.cov.stop()
        self.cov.save()
        
        # 生成HTML报告（可视化界面）
        html_report_dir = os.path.join(self.report_dir, "coverage_html")
        os.makedirs(html_report_dir, exist_ok=True)
        self.cov.html_report(directory=html_report_dir)
        
        # 生成XML报告（用于CI/CD集成，如Jenkins）
        xml_report_path = os.path.join(self.report_dir, "coverage.xml")
        self.cov.xml_report(outfile=xml_report_path)
        
        print(f"覆盖率报告生成完成：\n- HTML: {html_report_dir}\n- XML: {xml_report_path}")
        return {
            "html_report": html_report_dir,
            "xml_report": xml_report_path,
            "coverage_percent": self.cov.report()  # 打印控制台覆盖率摘要
        }
    
    def run_tests_with_coverage(self, test_command):
        """运行测试并自动收集覆盖率
        
        Args:
            test_command: 测试执行命令（如 "pytest tests/"）
        """
        self.start_collection()
        try:
            subprocess.run(test_command, shell=True, check=True)
        except subprocess.CalledProcessError as e:
            print(f"测试执行失败: {e}")
            return None
        finally:
            return self.stop_collection()

# 示例：运行测试并收集覆盖率
if __name__ == "__main__":
    coverage_tool = CodeCoverage(
        source_dir="./src",   # 源码目录
        report_dir="./reports/coverage"  # 报告输出目录
    )
    coverage_tool.run_tests_with_coverage("pytest tests/")  # 假设用pytest

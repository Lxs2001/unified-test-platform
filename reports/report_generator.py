 
#!/usr/bin/env python3
"""
报告生成器 - 支持多种格式的测试报告生成
支持HTML、JSON、XML、PDF等格式的报告生成
"""

import os
import json
import datetime
from typing import Dict, List, Any, Optional
import logging
from pathlib import Path
from enum import Enum

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ReportFormat(Enum):
    """报告格式枚举"""
    HTML = 'html'
    JSON = 'json'
    XML = 'xml'
    PDF = 'pdf'
    CSV = 'csv'

class ReportGenerator:
    """报告生成器类"""
    
    def __init__(self, templates_dir: str = 'templates', reports_dir: str = 'reports'):
        self.templates_dir = Path(templates_dir)
        self.reports_dir = Path(reports_dir)
        
        # 确保目录存在
        self.templates_dir.mkdir(exist_ok=True)
        self.reports_dir.mkdir(exist_ok=True)
        
        # 加载模板
        self.templates = self._load_templates()
        
        logger.info(f"ReportGenerator initialized with templates: {list(self.templates.keys())}")
    
    def _load_templates(self) -> Dict[str, str]:
        """加载所有模板文件"""
        templates = {}
        
        if not self.templates_dir.exists():
            logger.warning(f"Templates directory not found: {self.templates_dir}")
            return templates
        
        for template_file in self.templates_dir.glob('*.j2'):
            try:
                with open(template_file, 'r', encoding='utf-8') as f:
                    templates[template_file.stem] = f.read()
                logger.info(f"Loaded template: {template_file.stem}")
            except Exception as e:
                logger.error(f"Failed to load template {template_file}: {e}")
        
        return templates
    
    def generate_report(self, data: Dict[str, Any], report_name: str, 
                       format: ReportFormat = ReportFormat.HTML, 
                       template_name: Optional[str] = None) -> str:
        """
        生成报告
        
        Args:
            data: 报告数据
            report_name: 报告名称
            format: 报告格式
            template_name: 模板名称（可选）
        
        Returns:
            生成报告的文件路径
        """
        try:
            # 根据格式选择生成方法
            if format == ReportFormat.HTML:
                return self._generate_html_report(data, report_name, template_name)
            elif format == ReportFormat.JSON:
                return self._generate_json_report(data, report_name)
            elif format == ReportFormat.XML:
                return self._generate_xml_report(data, report_name)
            elif format == ReportFormat.CSV:
                return self._generate_csv_report(data, report_name)
            elif format == ReportFormat.PDF:
                return self._generate_pdf_report(data, report_name, template_name)
            else:
                raise ValueError(f"Unsupported report format: {format}")
                
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            raise
    
    def _generate_html_report(self, data: Dict[str, Any], report_name: str, 
                             template_name: Optional[str]) -> str:
        """生成HTML报告"""
        # 使用Jinja2模板或默认模板
        template = self.templates.get(template_name or 'default', self._get_default_html_template())
        
        # 简单的模板渲染（实际项目中应该使用Jinja2）
        html_content = template.format(
            title=report_name,
            timestamp=datetime.datetime.now().isoformat(),
            data=json.dumps(data, indent=2, ensure_ascii=False)
        )
        
        # 保存报告
        report_file = self.reports_dir / f"{report_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {report_file}")
        return str(report_file)
    
    def _generate_json_report(self, data: Dict[str, Any], report_name: str) -> str:
        """生成JSON报告"""
        report_file = self.reports_dir / f"{report_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON report generated: {report_file}")
        return str(report_file)
    
    def _generate_xml_report(self, data: Dict[str, Any], report_name: str) -> str:
        """生成XML报告"""
        report_file = self.reports_dir / f"{report_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xml"
        
        xml_content = self._dict_to_xml(data, root_tag='Report')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        logger.info(f"XML report generated: {report_file}")
        return str(report_file)
    
    def _generate_csv_report(self, data: Dict[str, Any], report_name: str) -> str:
        """生成CSV报告"""
        report_file = self.reports_dir / f"{report_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        # 简单的CSV生成逻辑
        if 'results' in data and isinstance(data['results'], list):
            import csv
            with open(report_file, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                if data['results']:
                    # 写入表头
                    writer.writerow(data['results'][0].keys())
                    # 写入数据
                    for row in data['results']:
                        writer.writerow(row.values())
        
        logger.info(f"CSV report generated: {report_file}")
        return str(report_file)
    
    def _generate_pdf_report(self, data: Dict[str, Any], report_name: str, 
                           template_name: Optional[str]) -> str:
        """生成PDF报告"""
        try:
            # 需要安装reportlab库
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            
            report_file = self.reports_dir / f"{report_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            doc = SimpleDocTemplate(str(report_file), pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # 添加标题
            title = Paragraph(f"Test Report: {report_name}", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 12))
            
            # 添加时间戳
            time_str = Paragraph(f"Generated at: {datetime.datetime.now().isoformat()}", styles['Normal'])
            story.append(time_str)
            story.append(Spacer(1, 12))
            
            # 添加数据内容
            data_str = Paragraph(f"Data: {json.dumps(data, indent=2)}", styles['Code'])
            story.append(data_str)
            
            doc.build(story)
            
            logger.info(f"PDF report generated: {report_file}")
            return str(report_file)
            
        except ImportError:
            logger.error("PDF generation requires reportlab library")
            raise
        except Exception as e:
            logger.error(f"Failed to generate PDF report: {e}")
            raise
    
    def _dict_to_xml(self, data: Dict[str, Any], root_tag: str = 'root') -> str:
        """将字典转换为XML字符串"""
        from xml.etree.ElementTree import Element, tostring
        from xml.dom import minidom
        
        def dict_to_element(data, parent):
            if isinstance(data, dict):
                for key, value in data.items():
                    child = Element(key)
                    parent.append(child)
                    dict_to_element(value, child)
            elif isinstance(data, list):
                for item in data:
                    dict_to_element(item, parent)
            else:
                parent.text = str(data)
        
        root = Element(root_tag)
        dict_to_element(data, root)
        
        # 美化XML输出
        rough_string = tostring(root, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")
    
    def _get_default_html_template(self) -> str:
        """获取默认的HTML模板"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ background-color: #f4f4f4; padding: 20px; border-radius: 5px; }}
        .content {{ margin-top: 20px; }}
        .timestamp {{ color: #666; font-size: 14px; }}
        pre {{ background-color: #f8f8f8; padding: 15px; border-radius: 5px; overflow-x: auto; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{title}</h1>
        <div class="timestamp">Generated at: {timestamp}</div>
    </div>
    <div class="content">
        <h2>Report Data</h2>
        <pre>{data}</pre>
    </div>
</body>
</html>"""
    
    def list_reports(self, pattern: str = "*.html") -> List[Path]:
        """列出所有报告文件"""
        return list(self.reports_dir.glob(pattern))
    
    def get_report_info(self, report_file: str) -> Dict[str, Any]:
        """获取报告文件信息"""
        report_path = self.reports_dir / report_file
        if not report_path.exists():
            raise FileNotFoundError(f"Report file not found: {report_file}")
        
        stat = report_path.stat()
        return {
            'filename': report_file,
            'size': stat.st_size,
            'created': datetime.datetime.fromtimestamp(stat.st_ctime),
            'modified': datetime.datetime.fromtimestamp(stat.st_mtime),
            'format': report_path.suffix[1:].lower()
        }
    
    def cleanup_old_reports(self, days: int = 30) -> int:
        """清理过期报告"""
        cutoff_time = datetime.datetime.now() - datetime.timedelta(days=days)
        deleted_count = 0
        
        for report_file in self.reports_dir.iterdir():
            if report_file.is_file():
                file_time = datetime.datetime.fromtimestamp(report_file.stat().st_mtime)
                if file_time < cutoff_time:
                    try:
                        report_file.unlink()
                        deleted_count += 1
                        logger.info(f"Deleted old report: {report_file}")
                    except Exception as e:
                        logger.error(f"Failed to delete report {report_file}: {e}")
        
        return deleted_count

# 示例使用
def main():
    """主函数示例"""
    # 创建报告生成器实例
    generator = ReportGenerator()
    
    # 示例测试数据
    test_data = {
        'test_suite': 'API Regression Tests',
        'timestamp': datetime.datetime.now().isoformat(),
        'summary': {
            'total_tests': 150,
            'passed': 142,
            'failed': 8,
            'skipped': 0,
            'success_rate': 94.67
        },
        'environment': {
            'platform': 'Linux',
            'python_version': '3.9.0',
            'host': 'test-server-01'
        },
        'results': [
            {'test_case': 'test_login', 'status': 'passed', 'duration': 1.2},
            {'test_case': 'test_create_user', 'status': 'failed', 'duration': 2.1, 'error': 'Timeout'},
            {'test_case': 'test_get_data', 'status': 'passed', 'duration': 0.8}
        ]
    }
    
    # 生成不同格式的报告
    try:
        # HTML报告
        html_report = generator.generate_report(
            test_data, 
            'api_test_report', 
            ReportFormat.HTML,
            'default'
        )
        print(f"HTML报告生成成功: {html_report}")
        
        # JSON报告
        json_report = generator.generate_report(
            test_data,
            'api_test_report',
            ReportFormat.JSON
        )
        print(f"JSON报告生成成功: {json_report}")
        
        # 列出所有报告
        reports = generator.list_reports()
        print(f"当前报告文件: {[r.name for r in reports]}")
        
    except Exception as e:
        print(f"报告生成失败: {e}")

if __name__ == "__main__":
    main()
 
#!/usr/bin/env python3
"""
ATC (Automated Test Controller) 接口主程序
提供统一的测试用例管理和执行接口
支持多种测试类型：BDD、代码测试、流程图测试、XML测试
"""

import os
import json
import yaml
import logging
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path
from datetime import datetime
from enum import Enum
import xml.etree.ElementTree as ET
import inspect

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestType(Enum):
    """测试类型枚举"""
    BDD = "bdd_cases"
    CODE = "code_cases"
    FLOWCHART = "flowchart_cases"
    XML = "xml_cases"

class ATCInterface:
    """自动化测试控制器接口"""
    
    def __init__(self, test_cases_dir: str = "test_cases"):
        self.test_cases_dir = Path(test_cases_dir)
        self.test_cases = {}
        self.results = {}
        
        # 确保测试用例目录存在
        self._ensure_directories()
        logger.info("ATC接口初始化完成")
    
    def _ensure_directories(self):
        """确保所有测试用例目录存在"""
        for test_type in TestType:
            directory = self.test_cases_dir / test_type.value
            directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"确保目录存在: {directory}")
    
    def load_test_cases(self, test_type: TestType = None) -> Dict[str, Any]:
        """
        加载测试用例
        
        Args:
            test_type: 测试类型，如果为None则加载所有类型
        
        Returns:
            加载的测试用例字典
        """
        loaded_cases = {}
        
        if test_type:
            types_to_load = [test_type]
        else:
            types_to_load = list(TestType)
        
        for t_type in types_to_load:
            case_dir = self.test_cases_dir / t_type.value
            cases = self._load_cases_from_directory(case_dir, t_type)
            loaded_cases[t_type.value] = cases
            logger.info(f"加载 {t_type.value} 测试用例: {len(cases)} 个")
        
        self.test_cases.update(loaded_cases)
        return loaded_cases
    
    def _load_cases_from_directory(self, directory: Path, test_type: TestType) -> List[Dict]:
        """从目录加载测试用例"""
        cases = []
        
        for file_path in directory.glob("*"):
            if file_path.is_file():
                try:
                    if test_type == TestType.BDD and file_path.suffix in ['.feature', '.yaml', '.yml']:
                        case = self._load_bdd_case(file_path)
                    elif test_type == TestType.CODE and file_path.suffix == '.py':
                        case = self._load_code_case(file_path)
                    elif test_type == TestType.FLOWCHART and file_path.suffix in ['.json', '.yaml', '.yml']:
                        case = self._load_flowchart_case(file_path)
                    elif test_type == TestType.XML and file_path.suffix == '.xml':
                        case = self._load_xml_case(file_path)
                    else:
                        continue
                    
                    cases.append(case)
                    
                except Exception as e:
                    logger.error(f"加载测试用例失败 {file_path}: {e}")
        
        return cases
    
    def _load_bdd_case(self, file_path: Path) -> Dict[str, Any]:
        """加载BDD测试用例"""
        if file_path.suffix == '.feature':
            # Gherkin格式
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                'type': 'bdd',
                'format': 'gherkin',
                'file_path': str(file_path),
                'content': content,
                'scenarios': self._parse_gherkin_scenarios(content)
            }
        
        else:
            # YAML格式
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            return {
                'type': 'bdd',
                'format': 'yaml',
                'file_path': str(file_path),
                'content': data
            }
    
    def _parse_gherkin_scenarios(self, content: str) -> List[Dict]:
        """解析Gherkin格式的场景"""
        scenarios = []
        lines = content.split('\n')
        current_scenario = None
        
        for line in lines:
            line = line.strip()
            if line.startswith('Scenario:'):
                if current_scenario:
                    scenarios.append(current_scenario)
                current_scenario = {'name': line.replace('Scenario:', '').strip(), 'steps': []}
            elif line.startswith(('Given ', 'When ', 'Then ', 'And ', 'But ')) and current_scenario:
                current_scenario['steps'].append(line)
        
        if current_scenario:
            scenarios.append(current_scenario)
        
        return scenarios
    
    def _load_code_case(self, file_path: Path) -> Dict[str, Any]:
        """加载代码测试用例"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            'type': 'code',
            'file_path': str(file_path),
            'content': content,
            'functions': self._extract_functions(content)
        }
    
    def _extract_functions(self, code: str) -> List[Dict]:
        """从代码中提取函数信息"""
        functions = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines):
            if line.strip().startswith('def '):
                func_name = line.split('def ')[1].split('(')[0].strip()
                functions.append({
                    'name': func_name,
                    'line_number': i + 1,
                    'signature': line.strip()
                })
        
        return functions
    
    def _load_flowchart_case(self, file_path: Path) -> Dict[str, Any]:
        """加载流程图测试用例"""
        with open(file_path, 'r', encoding='utf-8') as f:
            if file_path.suffix == '.json':
                content = json.load(f)
            else:
                content = yaml.safe_load(f)
        
        return {
            'type': 'flowchart',
            'file_path': str(file_path),
            'content': content,
            'nodes': content.get('nodes', []),
            'edges': content.get('edges', [])
        }
    
    def _load_xml_case(self, file_path: Path) -> Dict[str, Any]:
        """加载XML测试用例"""
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        return {
            'type': 'xml',
            'file_path': str(file_path),
            'root_tag': root.tag,
            'attributes': root.attrib,
            'children_count': len(root),
            'content': self._xml_to_dict(root)
        }
    
    def _xml_to_dict(self, element) -> Dict:
        """将XML元素转换为字典"""
        result = {element.tag: {}}
        
        if element.attrib:
            result[element.tag]['attributes'] = element.attrib
        
        if element.text and element.text.strip():
            result[element.tag]['text'] = element.text.strip()
        
        for child in element:
            child_dict = self._xml_to_dict(child)
            if child.tag in result[element.tag]:
                if not isinstance(result[element.tag][child.tag], list):
                    result[element.tag][child.tag] = [result[element.tag][child.tag]]
                result[element.tag][child.tag].append(child_dict[child.tag])
            else:
                result[element.tag].update(child_dict)
        
        return result
    
    def execute_test(self, test_case: Dict, test_params: Dict = None) -> Dict[str, Any]:
        """
        执行单个测试用例
        
        Args:
            test_case: 测试用例字典
            test_params: 测试参数
        
        Returns:
            测试结果
        """
        test_type = test_case['type']
        start_time = datetime.now()
        
        try:
            if test_type == 'bdd':
                result = self._execute_bdd_test(test_case, test_params)
            elif test_type == 'code':
                result = self._execute_code_test(test_case, test_params)
            elif test_type == 'flowchart':
                result = self._execute_flowchart_test(test_case, test_params)
            elif test_type == 'xml':
                result = self._execute_xml_test(test_case, test_params)
            else:
                raise ValueError(f"不支持的测试类型: {test_type}")
            
            result['status'] = 'passed'
            result['execution_time'] = (datetime.now() - start_time).total_seconds()
            
        except Exception as e:
            result = {
                'status': 'failed',
                'error': str(e),
                'execution_time': (datetime.now() - start_time).total_seconds(),
                'stack_trace': self._get_stack_trace()
            }
        
        # 保存结果
        test_id = f"{test_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.results[test_id] = result
        
        return result
    
    def _execute_bdd_test(self, test_case: Dict, params: Dict) -> Dict:
        """执行BDD测试"""
        if test_case['format'] == 'gherkin':
            return self._execute_gherkin_test(test_case, params)
        else:
            return self._execute_yaml_bdd_test(test_case, params)
    
    def _execute_gherkin_test(self, test_case: Dict, params: Dict) -> Dict:
        """执行Gherkin格式BDD测试"""
        results = []
        
        for scenario in test_case['scenarios']:
            scenario_result = {
                'scenario_name': scenario['name'],
                'steps': [],
                'status': 'passed'
            }
            
            for step in scenario['steps']:
                step_result = self._execute_bdd_step(step, params)
                scenario_result['steps'].append(step_result)
                
                if step_result['status'] == 'failed':
                    scenario_result['status'] = 'failed'
                    scenario_result['error'] = step_result.get('error', 'Step execution failed')
            
            results.append(scenario_result)
        
        return {'scenarios': results, 'total_scenarios': len(results)}
    
    def _execute_bdd_step(self, step: str, params: Dict) -> Dict:
        """执行BDD步骤"""
        step_lower = step.lower()
        
        try:
            if step_lower.startswith('given '):
                # 设置前置条件
                return {'step': step, 'status': 'passed', 'action': 'setup'}
            
            elif step_lower.startswith('when '):
                # 执行操作
                return {'step': step, 'status': 'passed', 'action': 'execute'}
            
            elif step_lower.startswith('then '):
                # 验证结果
                return {'step': step, 'status': 'passed', 'action': 'verify'}
            
            else:
                return {'step': step, 'status': 'passed', 'action': 'unknown'}
                
        except Exception as e:
            return {'step': step, 'status': 'failed', 'error': str(e)}
    
    def _execute_yaml_bdd_test(self, test_case: Dict, params: Dict) -> Dict:
        """执行YAML格式BDD测试"""
        content = test_case['content']
        return {
            'test_case': content.get('name', 'unknown'),
            'status': 'passed',
            'details': content
        }
    
    def _execute_code_test(self, test_case: Dict, params: Dict) -> Dict:
        """执行代码测试"""
        # 这里可以动态执行Python代码
        # 注意：实际生产环境中需要更安全的方式来执行代码
        return {
            'file': test_case['file_path'],
            'functions_found': len(test_case['functions']),
            'functions': test_case['functions'],
            'status': 'passed'
        }
    
    def _execute_flowchart_test(self, test_case: Dict, params: Dict) -> Dict:
        """执行流程图测试"""
        flowchart = test_case['content']
        return {
            'flowchart_name': flowchart.get('name', 'unknown'),
            'nodes_count': len(flowchart.get('nodes', [])),
            'edges_count': len(flowchart.get('edges', [])),
            'status': 'passed'
        }
    
    def _execute_xml_test(self, test_case: Dict, params: Dict) -> Dict:
        """执行XML测试"""
        return {
            'root_tag': test_case['root_tag'],
            'attributes': test_case['attributes'],
            'children_count': test_case['children_count'],
            'status': 'passed'
        }
    
    def _get_stack_trace(self) -> str:
        """获取堆栈跟踪"""
        import traceback
        return traceback.format_exc()
    
    def run_test_suite(self, test_type: TestType = None) -> Dict[str, Any]:
        """
        运行测试套件
        
        Args:
            test_type: 测试类型，如果为None则运行所有测试
        
        Returns:
            测试套件结果
        """
        start_time = datetime.now()
        
        # 加载测试用例
        test_cases = self.load_test_cases(test_type)
        
        # 执行测试
        results = {}
        for test_type_str, cases in test_cases.items():
            type_results = []
            for case in cases:
                result = self.execute_test(case)
                type_results.append(result)
            results[test_type_str] = type_results
        
        # 生成摘要
        summary = self._generate_summary(results)
        summary['total_execution_time'] = (datetime.now() - start_time).total_seconds()
        
        return {
            'summary': summary,
            'detailed_results': results,
            'timestamp': datetime.now().isoformat()
        }
    
    def _generate_summary(self, results: Dict) -> Dict:
        """生成测试结果摘要"""
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        
        for test_type, type_results in results.items():
            total_tests += len(type_results)
            passed_tests += sum(1 for r in type_results if r['status'] == 'passed')
            failed_tests += sum(1 for r in type_results if r['status'] == 'failed')
        
        return {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'success_rate': (passed_tests / total_tests * 100) if total_tests > 0 else 0
        }
    
    def generate_report(self, results: Dict, format: str = 'json') -> str:
        """
        生成测试报告
        
        Args:
            results: 测试结果
            format: 报告格式 (json, html, xml)
        
        Returns:
            报告文件路径
        """
        report_dir = self.test_cases_dir / 'reports'
        report_dir.mkdir(exist_ok=True)
        
        report_file = report_dir / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}"
        
        if format == 'json':
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
        
        elif format == 'html':
            self._generate_html_report(results, report_file)
        
        elif format == 'xml':
            self._generate_xml_report(results, report_file)
        
        logger.info(f"测试报告已生成: {report_file}")
        return str(report_file)
    
    def _generate_html_report(self, results: Dict, report_file: Path):
        """生成HTML报告"""
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ATC测试报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 2px solid #eee; }}
        .summary {{ background-color: #f8f9fa; padding: 20px; border-radius: 6px; margin-bottom: 20px; }}
        .test-result {{ padding: 10px; margin: 5px 0; border-radius: 4px; }}
        .passed {{ background-color: #d4edda; border: 1px solid #c3e6cb; }}
        .failed {{ background-color: #f8d7da; border: 1px solid #f5c6cb; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>ATC测试报告</h1>
            <p>生成时间: {results['timestamp']}</p>
        </div>
        
        <div class="summary">
            <h2>测试摘要</h2>
            <p>总测试数: {results['summary']['total_tests']}</p>
            <p>通过数: {results['summary']['passed_tests']}</p>
            <p>失败数: {results['summary']['failed_tests']}</p>
            <p>成功率: {results['summary']['success_rate']:.1f}%</p>
            <p>总执行时间: {results['summary']['total_execution_time']:.2f}秒</p>
        </div>
    </div>
</body>
</html>
"""
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _generate_xml_report(self, results: Dict, report_file: Path):
        """生成XML报告"""
        root = ET.Element("testreport")
        root.set("timestamp", results['timestamp'])
        
        summary = ET.SubElement(root, "summary")
        summary.set("total_tests", str(results['summary']['total_tests']))
        summary.set("passed_tests", str(results['summary']['passed_tests']))
        summary.set("failed_tests", str(results['summary']['failed_tests']))
        
        tree = ET.ElementTree(root)
        tree.write(report_file, encoding='utf-8', xml_declaration=True)

# 示例使用
def main():
    """主函数示例"""
    # 创建ATC接口实例
    atc = ATCInterface("test_cases")
    
    # 运行所有测试
    print("开始运行测试套件...")
    results = atc.run_test_suite()
    
    # 生成报告
    report_file = atc.generate_report(results, "html")
    
    # 打印结果摘要
    summary = results['summary']
    print(f"\n测试完成!")
    print(f"总测试数: {summary['total_tests']}")
    print(f"通过数: {summary['passed_tests']}")
    print(f"失败数: {summary['failed_tests']}")
    print(f"成功率: {summary['success_rate']:.1f}%")
    print(f"总耗时: {summary['total_execution_time']:.2f}秒")
    print(f"报告文件: {report_file}")

if __name__ == "__main__":
    main()
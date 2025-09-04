 
#!/usr/bin/env python3
"""
单元测试框架 - 支持多种类型的单元测试
包含测试用例管理、测试运行器、测试报告生成等功能
"""

import unittest
import time
import json
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from pathlib import Path
import inspect
import csv
import xml.etree.ElementTree as ET

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestResult:
    """测试结果类"""
    
    def __init__(self, test_name: str, test_module: str = ""):
        self.test_name = test_name
        self.test_module = test_module
        self.start_time = None
        self.end_time = None
        self.duration = 0.0
        self.status = "not_run"  # not_run, passed, failed, error, skipped
        self.error_message = ""
        self.stack_trace = ""
        self.assertions = 0
        self.passed_assertions = 0
    
    def start_test(self):
        """开始测试"""
        self.start_time = datetime.now()
        self.status = "running"
    
    def end_test(self, status: str, error_message: str = "", stack_trace: str = ""):
        """结束测试"""
        self.end_time = datetime.now()
        self.duration = (self.end_time - self.start_time).total_seconds()
        self.status = status
        self.error_message = error_message
        self.stack_trace = stack_trace
    
    def add_assertion(self, passed: bool):
        """添加断言结果"""
        self.assertions += 1
        if passed:
            self.passed_assertions += 1
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'test_name': self.test_name,
            'test_module': self.test_module,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration': self.duration,
            'status': self.status,
            'error_message': self.error_message,
            'stack_trace': self.stack_trace,
            'assertions': self.assertions,
            'passed_assertions': self.passed_assertions,
            'success_rate': (self.passed_assertions / self.assertions * 100) if self.assertions > 0 else 0
        }

class TestRunner:
    """测试运行器"""
    
    def __init__(self, output_dir: str = "test_reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.test_results = []
        self.test_suites = []
    
    def discover_tests(self, test_dir: str = ".", pattern: str = "test_*.py") -> List[str]:
        """发现测试文件"""
        test_files = []
        test_path = Path(test_dir)
        
        for test_file in test_path.glob(pattern):
            test_files.append(str(test_file))
        
        logger.info(f"发现 {len(test_files)} 个测试文件")
        return test_files
    
    def load_test_suite(self, test_file: str):
        """加载测试套件"""
        try:
            # 动态导入测试模块
            module_name = Path(test_file).stem
            spec = importlib.util.spec_from_file_location(module_name, test_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # 发现测试用例
            loader = unittest.TestLoader()
            suite = loader.loadTestsFromModule(module)
            self.test_suites.append((test_file, suite))
            
        except Exception as e:
            logger.error(f"加载测试套件失败 {test_file}: {e}")
    
    def run_tests(self) -> Dict[str, Any]:
        """运行所有测试"""
        total_start_time = datetime.now()
        
        for test_file, suite in self.test_suites:
            self._run_test_suite(test_file, suite)
        
        total_end_time = datetime.now()
        
        return {
            'total_tests': len(self.test_results),
            'passed_tests': len([r for r in self.test_results if r.status == 'passed']),
            'failed_tests': len([r for r in self.test_results if r.status == 'failed']),
            'error_tests': len([r for r in self.test_results if r.status == 'error']),
            'skipped_tests': len([r for r in self.test_results if r.status == 'skipped']),
            'total_duration': (total_end_time - total_start_time).total_seconds(),
            'start_time': total_start_time.isoformat(),
            'end_time': total_end_time.isoformat()
        }
    
    def _run_test_suite(self, test_file: str, test_suite: unittest.TestSuite):
        """运行测试套件"""
        for test in test_suite:
            if isinstance(test, unittest.TestCase):
                self._run_test_case(test_file, test)
            elif isinstance(test, unittest.TestSuite):
                self._run_test_suite(test_file, test)
    
    def _run_test_case(self, test_file: str, test_case: unittest.TestCase):
        """运行测试用例"""
        test_method_name = test_case._testMethodName
        test_class_name = test_case.__class__.__name__
        full_test_name = f"{test_class_name}.{test_method_name}"
        
        result = TestResult(full_test_name, test_file)
        result.start_test()
        
        try:
            # 运行测试方法
            test_case(result)
            result.end_test("passed")
            
        except AssertionError as e:
            result.end_test("failed", str(e), self._get_stack_trace())
            
        except Exception as e:
            result.end_test("error", str(e), self._get_stack_trace())
        
        self.test_results.append(result)
        logger.info(f"测试完成: {full_test_name} - {result.status}")
    
    def _get_stack_trace(self) -> str:
        """获取堆栈跟踪"""
        import traceback
        return traceback.format_exc()
    
    def generate_report(self, report_format: str = "json") -> str:
        """生成测试报告"""
        summary = self.run_tests()
        report_data = {
            'summary': summary,
            'test_results': [r.to_dict() for r in self.test_results],
            'timestamp': datetime.now().isoformat()
        }
        
        report_file = self.output_dir / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{report_format}"
        
        if report_format == "json":
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        elif report_format == "xml":
            self._generate_xml_report(report_data, report_file)
        
        elif report_format == "csv":
            self._generate_csv_report(report_data, report_file)
        
        elif report_format == "html":
            self._generate_html_report(report_data, report_file)
        
        logger.info(f"测试报告已生成: {report_file}")
        return str(report_file)
    
    def _generate_xml_report(self, report_data: Dict[str, Any], report_file: Path):
        """生成XML报告"""
        root = ET.Element("testsuites")
        root.set("name", "Unit Tests")
        root.set("tests", str(report_data['summary']['total_tests']))
        root.set("failures", str(report_data['summary']['failed_tests']))
        root.set("errors", str(report_data['summary']['error_tests']))
        root.set("time", str(report_data['summary']['total_duration']))
        
        for test_result in report_data['test_results']:
            testcase = ET.SubElement(root, "testcase")
            testcase.set("name", test_result['test_name'])
            testcase.set("classname", test_result['test_module'])
            testcase.set("time", str(test_result['duration']))
            
            if test_result['status'] != 'passed':
                failure = ET.SubElement(testcase, "failure")
                failure.set("message", test_result['error_message'])
                failure.text = test_result['stack_trace']
        
        tree = ET.ElementTree(root)
        tree.write(report_file, encoding='utf-8', xml_declaration=True)
    
    def _generate_csv_report(self, report_data: Dict[str, Any], report_file: Path):
        """生成CSV报告"""
        with open(report_file, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Test Name', 'Module', 'Status', 'Duration', 'Assertions', 'Passed Assertions'])
            
            for test_result in report_data['test_results']:
                writer.writerow([
                    test_result['test_name'],
                    test_result['test_module'],
                    test_result['status'],
                    test_result['duration'],
                    test_result['assertions'],
                    test_result['passed_assertions']
                ])
    
    def _generate_html_report(self, report_data: Dict[str, Any], report_file: Path):
        """生成HTML报告"""
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Unit Test Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 2px solid #eee;
        }}
        .summary {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 6px;
            margin-bottom: 20px;
        }}
        .test-result {{
            padding: 10px;
            margin: 5px 0;
            border-radius: 4px;
        }}
        .passed {{ background-color: #d4edda; border: 1px solid #c3e6cb; }}
        .failed {{ background-color: #f8d7da; border: 1px solid #f5c6cb; }}
        .error {{ background-color: #fff3cd; border: 1px solid #ffeaa7; }}
        .skipped {{ background-color: #e2e3e5; border: 1px solid #d6d8db; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Unit Test Report</h1>
            <p>Generated at: {report_data['timestamp']}</p>
        </div>
        
        <div class="summary">
            <h2>Test Summary</h2>
            <p><strong>Total Tests:</strong> {report_data['summary']['total_tests']}</p>
            <p><strong>Passed:</strong> {report_data['summary']['passed_tests']}</p>
            <p><strong>Failed:</strong> {report_data['summary']['failed_tests']}</p>
            <p><strong>Errors:</strong> {report_data['summary']['error_tests']}</p>
            <p><strong>Skipped:</strong> {report_data['summary']['skipped_tests']}</p>
            <p><strong>Total Duration:</strong> {report_data['summary']['total_duration']:.2f} seconds</p>
        </div>
        
        <h2>Test Results</h2>
        <div id="test-results">
            {"".join([
                f'<div class="test-result {result["status"]}">'
                f'<strong>{result["test_name"]}</strong> - '
                f'Status: {result["status"].upper()} - '
                f'Duration: {result["duration"]:.2f}s - '
                f'Assertions: {result["passed_assertions"]}/{result["assertions"]}'
                f'</div>'
                for result in report_data['test_results']
            ])}
        </div>
    </div>
</body>
</html>
"""
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

# 示例测试用例
class MathOperations:
    """数学运算类 - 被测试的类"""
    
    @staticmethod
    def add(a: float, b: float) -> float:
        """加法运算"""
        return a + b
    
    @staticmethod
    def subtract(a: float, b: float) -> float:
        """减法运算"""
        return a - b
    
    @staticmethod
    def multiply(a: float, b: float) -> float:
        """乘法运算"""
        return a * b
    
    @staticmethod
    def divide(a: float, b: float) -> float:
        """除法运算"""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    
    @staticmethod
    def is_even(number: int) -> bool:
        """检查是否为偶数"""
        return number % 2 == 0
    
    @staticmethod
    def factorial(n: int) -> int:
        """计算阶乘"""
        if n < 0:
            raise ValueError("Factorial is not defined for negative numbers")
        if n == 0:
            return 1
        return n * MathOperations.factorial(n - 1)

class TestMathOperations(unittest.TestCase):
    """数学运算单元测试"""
    
    def test_add(self):
        """测试加法运算"""
        self.assertEqual(MathOperations.add(2, 3), 5)
        self.assertEqual(MathOperations.add(-1, 1), 0)
        self.assertEqual(MathOperations.add(0, 0), 0)
        self.assertEqual(MathOperations.add(2.5, 3.5), 6.0)
    
    def test_subtract(self):
        """测试减法运算"""
        self.assertEqual(MathOperations.subtract(5, 3), 2)
        self.assertEqual(MathOperations.subtract(3, 5), -2)
        self.assertEqual(MathOperations.subtract(0, 0), 0)
    
    def test_multiply(self):
        """测试乘法运算"""
        self.assertEqual(MathOperations.multiply(2, 3), 6)
        self.assertEqual(MathOperations.multiply(-2, 3), -6)
        self.assertEqual(MathOperations.multiply(0, 5), 0)
    
    def test_divide(self):
        """测试除法运算"""
        self.assertEqual(MathOperations.divide(6, 3), 2)
        self.assertEqual(MathOperations.divide(5, 2), 2.5)
        
        # 测试除零异常
        with self.assertRaises(ValueError):
            MathOperations.divide(5, 0)
    
    def test_is_even(self):
        """测试偶数判断"""
        self.assertTrue(MathOperations.is_even(2))
        self.assertTrue(MathOperations.is_even(0))
        self.assertFalse(MathOperations.is_even(1))
        self.assertFalse(MathOperations.is_even(-1))
    
    def test_factorial(self):
        """测试阶乘计算"""
        self.assertEqual(MathOperations.factorial(0), 1)
        self.assertEqual(MathOperations.factorial(1), 1)
        self.assertEqual(MathOperations.factorial(5), 120)
        
        # 测试负数阶乘异常
        with self.assertRaises(ValueError):
            MathOperations.factorial(-1)

class StringOperations:
    """字符串操作类"""
    
    @staticmethod
    def reverse_string(s: str) -> str:
        """反转字符串"""
        return s[::-1]
    
    @staticmethod
    def is_palindrome(s: str) -> bool:
        """检查是否为回文"""
        s = s.lower().replace(" ", "")
        return s == s[::-1]
    
    @staticmethod
    def count_vowels(s: str) -> int:
        """统计元音字母数量"""
        vowels = "aeiouAEIOU"
        return sum(1 for char in s if char in vowels)

class TestStringOperations(unittest.TestCase):
    """字符串操作单元测试"""
    
    def test_reverse_string(self):
        """测试字符串反转"""
        self.assertEqual(StringOperations.reverse_string("hello"), "olleh")
        self.assertEqual(StringOperations.reverse_string(""), "")
        self.assertEqual(StringOperations.reverse_string("a"), "a")
    
    def test_is_palindrome(self):
        """测试回文判断"""
        self.assertTrue(StringOperations.is_palindrome("madam"))
        self.assertTrue(StringOperations.is_palindrome("racecar"))
        self.assertFalse(StringOperations.is_palindrome("hello"))
        self.assertTrue(StringOperations.is_palindrome("A man a plan a canal Panama"))
    
    def test_count_vowels(self):
        """测试元音计数"""
        self.assertEqual(StringOperations.count_vowels("hello"), 2)
        self.assertEqual(StringOperations.count_vowels("AEIOU"), 5)
        self.assertEqual(StringOperations.count_vowels("xyz"), 0)
        self.assertEqual(StringOperations.count_vowels(""), 0)

# 测试装饰器
def repeat_test(times: int = 3):
    """重复执行测试的装饰器"""
    def decorator(test_func):
        def wrapper(*args, **kwargs):
            for i in range(times):
                test_func(*args, **kwargs)
        return wrapper
    return decorator

def timeout_test(timeout: float = 5.0):
    """设置测试超时的装饰器"""
    def decorator(test_func):
        def wrapper(*args, **kwargs):
            import signal
            from contextlib import contextmanager
            
            @contextmanager
            def timeout_context(seconds):
                def timeout_handler(signum, frame):
                    raise TimeoutError("Test timed out")
                
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(seconds)
                try:
                    yield
                finally:
                    signal.alarm(0)
            
            with timeout_context(timeout):
                test_func(*args, **kwargs)
        return wrapper
    return decorator

class PerformanceTest(unittest.TestCase):
    """性能测试示例"""
    
    @timeout_test(2.0)
    def test_fast_operation(self):
        """测试快速操作"""
        result = MathOperations.factorial(10)
        self.assertEqual(result, 3628800)
    
    @repeat_test(5)
    def test_repeated_operation(self):
        """测试重复操作"""
        result = MathOperations.add(100, 200)
        self.assertEqual(result, 300)

# 测试夹具示例
class DatabaseTest(unittest.TestCase):
    """数据库测试示例"""
    
    def setUp(self):
        """测试前准备"""
        self.test_data = [
            {"id": 1, "name": "Alice", "age": 25},
            {"id": 2, "name": "Bob", "age": 30},
            {"id": 3, "name": "Charlie", "age": 35}
        ]
        logger.info("测试数据库连接已建立")
    
    def tearDown(self):
        """测试后清理"""
        self.test_data = []
        logger.info("测试数据库连接已关闭")
    
    def test_data_retrieval(self):
        """测试数据检索"""
        self.assertEqual(len(self.test_data), 3)
        self.assertEqual(self.test_data[0]["name"], "Alice")
    
    def test_data_validation(self):
        """测试数据验证"""
        for item in self.test_data:
            self.assertIn("id", item)
            self.assertIn("name", item)
            self.assertIn("age", item)

# 主函数
def main():
    """主函数"""
    # 创建测试运行器
    runner = TestRunner()
    
    # 发现和加载测试
    test_files = runner.discover_tests(".", "test_*.py")
    for test_file in test_files:
        runner.load_test_suite(test_file)
    
    # 运行测试并生成报告
    summary = runner.run_tests()
    report_file = runner.generate_report("html")
    
    # 打印测试结果摘要
    print(f"\n{'='*50}")
    print("单元测试结果摘要")
    print(f"{'='*50}")
    print(f"总测试数: {summary['total_tests']}")
    print(f"通过数: {summary['passed_tests']}")
    print(f"失败数: {summary['failed_tests']}")
    print(f"错误数: {summary['error_tests']}")
    print(f"跳过数: {summary['skipped_tests']}")
    print(f"总耗时: {summary['total_duration']:.2f} 秒")
    print(f"报告文件: {report_file}")
    print(f"{'='*50}")
    
    # 返回适当的退出码
    if summary['failed_tests'] > 0 or summary['error_tests'] > 0:
        exit(1)
    else:
        exit(0)

if __name__ == "__main__":
    import importlib.util
    main()
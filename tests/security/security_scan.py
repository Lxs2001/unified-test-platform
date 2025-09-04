 
#!/usr/bin/env python3
"""
安全扫描工具 - 综合安全检测模块
支持漏洞扫描、安全配置检查、恶意代码检测等功能
"""

import os
import re
import json
import hashlib
import subprocess
import requests
from typing import Dict, List, Any, Optional, Tuple
import logging
from pathlib import Path
from datetime import datetime
import socket
import ssl
import xml.etree.ElementTree as ET
import yaml
import configparser

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SecurityScanner:
    """综合安全扫描器"""
    
    def __init__(self, output_dir: str = 'security_reports'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # 已知漏洞数据库
        self.known_vulnerabilities = self._load_vulnerability_db()
        
        # 恶意代码特征库
        self.malware_signatures = self._load_malware_signatures()
        
        logger.info("SecurityScanner initialized")
    
    def _load_vulnerability_db(self) -> Dict[str, Any]:
        """加载漏洞数据库"""
        # 这里可以连接外部漏洞数据库或使用本地数据
        return {
            'common_vulnerabilities': {
                'sql_injection': {
                    'severity': 'high',
                    'description': 'SQL注入漏洞',
                    'patterns': [
                        r'SELECT.*FROM',
                        r'UNION.*SELECT',
                        r'OR.*1=1',
                        r';.*--',
                        r'EXEC.*\(\)'
                    ]
                },
                'xss': {
                    'severity': 'medium',
                    'description': '跨站脚本攻击漏洞',
                    'patterns': [
                        r'<script>',
                        r'javascript:',
                        r'onerror=',
                        r'onload=',
                        r'alert\(\)'
                    ]
                },
                'path_traversal': {
                    'severity': 'high',
                    'description': '路径遍历漏洞',
                    'patterns': [
                        r'\.\./',
                        r'\.\.\\',
                        r'/etc/passwd',
                        r'/proc/self',
                        r'C:\\Windows\\'
                    ]
                }
            }
        }
    
    def _load_malware_signatures(self) -> Dict[str, Any]:
        """加载恶意代码特征库"""
        return {
            'suspicious_patterns': [
                r'eval\(.*\)',
                r'exec\(.*\)',
                r'system\(.*\)',
                r'subprocess\.call',
                r'os\.popen',
                r'__import__\(.*\)',
                r'base64\.b64decode',
                r'pickle\.loads',
                r'marshal\.loads',
                r'ctypes\.'
            ],
            'malicious_ips': [
                '192.168.0.100',
                '10.0.0.50'
            ],
            'suspicious_domains': [
                'malicious-domain.com',
                'evil-site.org'
            ]
        }
    
    def scan_directory(self, directory_path: str, scan_type: str = 'full') -> Dict[str, Any]:
        """
        扫描目录中的安全漏洞
        
        Args:
            directory_path: 要扫描的目录路径
            scan_type: 扫描类型（quick/full）
        
        Returns:
            扫描结果
        """
        scan_results = {
            'scan_id': f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'start_time': datetime.now().isoformat(),
            'directory': directory_path,
            'files_scanned': 0,
            'vulnerabilities_found': 0,
            'malicious_files': 0,
            'details': {}
        }
        
        try:
            dir_path = Path(directory_path)
            if not dir_path.exists() or not dir_path.is_dir():
                raise ValueError(f"目录不存在或不是有效目录: {directory_path}")
            
            # 扫描所有文件
            for file_path in dir_path.rglob('*'):
                if file_path.is_file():
                    scan_results['files_scanned'] += 1
                    
                    # 根据文件类型进行不同的扫描
                    file_results = self._scan_file(file_path, scan_type)
                    
                    if file_results['vulnerabilities'] or file_results['is_malicious']:
                        scan_results['details'][str(file_path)] = file_results
                        if file_results['vulnerabilities']:
                            scan_results['vulnerabilities_found'] += len(file_results['vulnerabilities'])
                        if file_results['is_malicious']:
                            scan_results['malicious_files'] += 1
            
            scan_results['end_time'] = datetime.now().isoformat()
            scan_results['scan_duration'] = (
                datetime.fromisoformat(scan_results['end_time']) - 
                datetime.fromisoformat(scan_results['start_time'])
            ).total_seconds()
            
            logger.info(f"目录扫描完成: {scan_results['files_scanned']} 个文件, "
                       f"{scan_results['vulnerabilities_found']} 个漏洞, "
                       f"{scan_results['malicious_files']} 个恶意文件")
            
        except Exception as e:
            logger.error(f"目录扫描失败: {e}")
            scan_results['error'] = str(e)
        
        return scan_results
    
    def _scan_file(self, file_path: Path, scan_type: str) -> Dict[str, Any]:
        """扫描单个文件"""
        file_results = {
            'file_type': file_path.suffix,
            'file_size': file_path.stat().st_size,
            'last_modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
            'vulnerabilities': [],
            'is_malicious': False,
            'security_issues': []
        }
        
        try:
            # 根据文件类型进行不同的检查
            if file_path.suffix in ['.py', '.js', '.java', '.php', '.html']:
                # 源代码文件检查
                file_results.update(self._scan_source_code(file_path))
            
            elif file_path.suffix in ['.json', '.yml', '.yaml', '.ini', '.conf']:
                # 配置文件检查
                file_results.update(self._scan_config_file(file_path))
            
            elif file_path.suffix in ['.exe', '.dll', '.so', '.dylib']:
                # 二进制文件检查
                file_results.update(self._scan_binary_file(file_path))
            
            else:
                # 其他文件类型的基本检查
                file_results.update(self._scan_general_file(file_path))
                
        except Exception as e:
            logger.error(f"文件扫描错误 {file_path}: {e}")
            file_results['error'] = str(e)
        
        return file_results
    
    def _scan_source_code(self, file_path: Path) -> Dict[str, Any]:
        """扫描源代码文件"""
        results = {'vulnerabilities': [], 'is_malicious': False}
        
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            # 检查已知漏洞模式
            for vuln_name, vuln_info in self.known_vulnerabilities['common_vulnerabilities'].items():
                for pattern in vuln_info['patterns']:
                    if re.search(pattern, content, re.IGNORECASE):
                        results['vulnerabilities'].append({
                            'type': vuln_name,
                            'severity': vuln_info['severity'],
                            'description': vuln_info['description'],
                            'pattern_found': pattern
                        })
            
            # 检查恶意代码模式
            for pattern in self.malware_signatures['suspicious_patterns']:
                if re.search(pattern, content):
                    results['is_malicious'] = True
                    results['security_issues'].append({
                        'type': 'suspicious_code',
                        'description': '发现可疑代码模式',
                        'pattern': pattern
                    })
            
            # 检查硬编码的敏感信息
            sensitive_patterns = [
                r'password\s*=\s*["\'].*["\']',
                r'api_key\s*=\s*["\'].*["\']',
                r'secret_key\s*=\s*["\'].*["\']',
                r'token\s*=\s*["\'].*["\']',
                r'[\w\.-]+@[\w\.-]+\.\w+',  # 电子邮件
                r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'  # 电话号码
            ]
            
            for pattern in sensitive_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    results['security_issues'].append({
                        'type': 'sensitive_data',
                        'description': '发现可能的敏感信息',
                        'pattern': pattern,
                        'matches': matches[:5]  # 只显示前5个匹配
                    })
                    
        except UnicodeDecodeError:
            logger.warning(f"无法读取文件（编码问题）: {file_path}")
        
        return results
    
    def _scan_config_file(self, file_path: Path) -> Dict[str, Any]:
        """扫描配置文件"""
        results = {'security_issues': []}
        
        try:
            content = file_path.read_text(encoding='utf-8')
            
            if file_path.suffix == '.json':
                config_data = json.loads(content)
                results.update(self._check_json_config(config_data))
            
            elif file_path.suffix in ['.yml', '.yaml']:
                config_data = yaml.safe_load(content)
                results.update(self._check_yaml_config(config_data))
            
            elif file_path.suffix in ['.ini', '.conf']:
                config = configparser.ConfigParser()
                config.read_string(content)
                results.update(self._check_ini_config(config))
                
        except Exception as e:
            logger.warning(f"配置文件解析错误 {file_path}: {e}")
        
        return results
    
    def _check_json_config(self, config_data: Dict) -> Dict[str, Any]:
        """检查JSON配置安全性"""
        issues = []
        
        # 检查敏感配置
        sensitive_keys = ['password', 'secret', 'key', 'token', 'credential']
        for key, value in config_data.items():
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                if value and value != '':  # 不是空值
                    issues.append({
                        'type': 'sensitive_config',
                        'key': key,
                        'description': '发现敏感配置项'
                    })
        
        return {'security_issues': issues}
    
    def _check_yaml_config(self, config_data: Dict) -> Dict[str, Any]:
        """检查YAML配置安全性"""
        return self._check_json_config(config_data)  # 类似的检查逻辑
    
    def _check_ini_config(self, config: configparser.ConfigParser) -> Dict[str, Any]:
        """检查INI配置安全性"""
        issues = []
        
        for section in config.sections():
            for key, value in config[section].items():
                sensitive_keys = ['password', 'secret', 'key', 'token']
                if any(sensitive in key.lower() for sensitive in sensitive_keys):
                    if value and value != '':
                        issues.append({
                            'type': 'sensitive_config',
                            'section': section,
                            'key': key,
                            'description': '发现敏感配置项'
                        })
        
        return {'security_issues': issues}
    
    def _scan_binary_file(self, file_path: Path) -> Dict[str, Any]:
        """扫描二进制文件"""
        results = {'is_malicious': False, 'security_issues': []}
        
        try:
            # 计算文件哈希值
            file_hash = self._calculate_file_hash(file_path)
            results['file_hash'] = file_hash
            
            # 检查文件签名（简单版本）
            with open(file_path, 'rb') as f:
                file_header = f.read(100)  # 读取文件头
            
            # 检查常见的可执行文件签名
            if file_header.startswith(b'MZ'):  # Windows PE文件
                results['file_type'] = 'Windows executable'
            
            elif file_header.startswith(b'\x7fELF'):  # ELF文件
                results['file_type'] = 'Linux executable'
            
            elif file_header.startswith(b'\xca\xfe\xba\xbe'):  # Mach-O文件
                results['file_type'] = 'macOS executable'
            
            # 可以在这里添加更多的二进制文件分析逻辑
            
        except Exception as e:
            logger.warning(f"二进制文件分析错误 {file_path}: {e}")
        
        return results
    
    def _scan_general_file(self, file_path: Path) -> Dict[str, Any]:
        """扫描通用文件"""
        results = {}
        
        try:
            # 计算文件哈希值
            file_hash = self._calculate_file_hash(file_path)
            results['file_hash'] = file_hash
            
            # 检查文件权限
            file_stat = file_path.stat()
            if file_stat.st_mode & 0o777 == 0o777:  # 所有用户都有读写执行权限
                results['security_issues'] = [{
                    'type': 'insecure_permissions',
                    'description': '文件权限过于宽松',
                    'permissions': oct(file_stat.st_mode & 0o777)
                }]
                
        except Exception as e:
            logger.warning(f"通用文件分析错误 {file_path}: {e}")
        
        return results
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """计算文件哈希值"""
        hash_md5 = hashlib.md5()
        hash_sha256 = hashlib.sha256()
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
                hash_sha256.update(chunk)
        
        return {
            'md5': hash_md5.hexdigest(),
            'sha256': hash_sha256.hexdigest()
        }
    
    def network_security_scan(self, target: str, port: int = None) -> Dict[str, Any]:
        """
        网络安全扫描
        
        Args:
            target: 目标主机或IP地址
            port: 端口号（可选）
        
        Returns:
            网络扫描结果
        """
        scan_results = {
            'target': target,
            'scan_time': datetime.now().isoformat(),
            'open_ports': [],
            'security_issues': []
        }
        
        try:
            # 端口扫描
            if port:
                # 扫描指定端口
                ports_to_scan = [port]
            else:
                # 扫描常见端口
                ports_to_scan = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3306, 3389, 5432]
            
            for port in ports_to_scan:
                if self._check_port_open(target, port):
                    scan_results['open_ports'].append({
                        'port': port,
                        'service': self._get_service_name(port),
                        'status': 'open'
                    })
            
            # SSL/TLS检查
            if 443 in [p['port'] for p in scan_results['open_ports']]:
                ssl_info = self._check_ssl_security(target)
                scan_results['ssl_info'] = ssl_info
            
            logger.info(f"网络扫描完成: {target}, 发现 {len(scan_results['open_ports'])} 个开放端口")
            
        except Exception as e:
            logger.error(f"网络扫描失败: {e}")
            scan_results['error'] = str(e)
        
        return scan_results
    
    def _check_port_open(self, host: str, port: int, timeout: float = 2.0) -> bool:
        """检查端口是否开放"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(timeout)
                result = sock.connect_ex((host, port))
                return result == 0
        except Exception:
            return False
    
    def _get_service_name(self, port: int) -> str:
        """获取端口对应的服务名称"""
        services = {
            21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP',
            53: 'DNS', 80: 'HTTP', 110: 'POP3', 143: 'IMAP',
            443: 'HTTPS', 993: 'IMAPS', 995: 'POP3S',
            3306: 'MySQL', 3389: 'RDP', 5432: 'PostgreSQL'
        }
        return services.get(port, 'Unknown')
    
    def _check_ssl_security(self, host: str) -> Dict[str, Any]:
        """检查SSL/TLS安全性"""
        ssl_info = {}
        
        try:
            context = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=host) as ssock:
                    ssl_info = {
                        'version': ssock.version(),
                        'cipher': ssock.cipher(),
                        'certificate': self._get_certificate_info(ssock.getpeercert())
                    }
        except Exception as e:
            logger.warning(f"SSL检查失败: {e}")
            ssl_info['error'] = str(e)
        
        return ssl_info
    
    def _get_certificate_info(self, cert: Dict) -> Dict[str, Any]:
        """获取证书信息"""
        if not cert:
            return {}
        
        return {
            'subject': dict(x[0] for x in cert.get('subject', [])),
            'issuer': dict(x[0] for x in cert.get('issuer', [])),
            'valid_from': cert.get('notBefore', ''),
            'valid_until': cert.get('notAfter', ''),
            'serial_number': cert.get('serialNumber', '')
        }
    
    def generate_security_report(self, scan_results: Dict[str, Any], 
                               report_format: str = 'json') -> str:
        """
        生成安全报告
        
        Args:
            scan_results: 扫描结果
            report_format: 报告格式（json/html）
        
        Returns:
            报告文件路径
        """
        report_id = scan_results.get('scan_id', f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        report_file = self.output_dir / f"{report_id}.{report_format}"
        
        try:
            if report_format == 'json':
                with open(report_file, 'w', encoding='utf-8') as f:
                    json.dump(scan_results, f, indent=2, ensure_ascii=False)
            
            elif report_format == 'html':
                html_content = self._generate_html_report(scan_results)
                with open(report_file, 'w', encoding='utf-8') as f:
                    f.write(html_content)
            
            logger.info(f"安全报告已生成: {report_file}")
            return str(report_file)
            
        except Exception as e:
            logger.error(f"报告生成失败: {e}")
            raise
    
    def _generate_html_report(self, scan_results: Dict[str, Any]) -> str:
        """生成HTML格式的安全报告"""
        return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>安全扫描报告 - {scan_results.get('scan_id', '')}</title>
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
        .vulnerability {{
            background-color: #fff3cd;
            border: 1px solid #ffeaa7;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
        }}
        .critical {{
            background-color: #f8d7da;
            border-color: #f5c6cb;
        }}
        .warning {{
            background-color: #fff3cd;
            border-color: #ffeaa7;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛡️ 安全扫描报告</h1>
            <p>扫描ID: {scan_results.get('scan_id', 'N/A')}</p>
            <p>扫描时间: {scan_results.get('start_time', 'N/A')}</p>
        </div>
        
        <div class="summary">
            <h2>扫描摘要</h2>
            <p><strong>扫描目录:</strong> {scan_results.get('directory', 'N/A')}</p>
            <p><strong>扫描文件数:</strong> {scan_results.get('files_scanned', 0)}</p>
            <p><strong>发现漏洞:</strong> {scan_results.get('vulnerabilities_found', 0)}</p>
            <p><strong>恶意文件:</strong> {scan_results.get('malicious_files', 0)}</p>
            <p><strong>扫描耗时:</strong> {scan_results.get('scan_duration', 0):.2f} 秒</p>
        </div>
        
        <h2>详细结果</h2>
        <div id="detailed-results">
            <!-- 这里可以添加详细的扫描结果 -->
        </div>
    </div>
</body>
</html>
"""

# 示例使用
def main():
    """主函数示例"""
    # 创建安全扫描器实例
    scanner = SecurityScanner()
    
    # 扫描当前目录
    print("开始安全扫描...")
    scan_results = scanner.scan_directory('.', scan_type='full')
    
    # 生成报告
    report_file = scanner.generate_security_report(scan_results, 'json')
    print(f"扫描报告已生成: {report_file}")
    
    # 显示摘要信息
    print(f"\n扫描摘要:")
    print(f"文件数: {scan_results['files_scanned']}")
    print(f"漏洞数: {scan_results['vulnerabilities_found']}")
    print(f"恶意文件: {scan_results['malicious_files']}")
    
    # 网络扫描示例
    print("\n开始网络扫描...")
    network_scan = scanner.network_security_scan('example.com')
    print(f"开放端口: {[p['port'] for p in network_scan['open_ports']]}")

if __name__ == "__main__":
    main()
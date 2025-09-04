 
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
import logging
from io import StringIO

class XMLHelper:
    """XML操作助手类"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def parse_xml(self, xml_content: str) -> Optional[ET.Element]:
        """解析XML内容"""
        try:
            return ET.fromstring(xml_content)
        except ET.ParseError as e:
            self.logger.error(f"Failed to parse XML: {e}")
            return None
    
    def parse_xml_file(self, file_path: str) -> Optional[ET.Element]:
        """解析XML文件"""
        try:
            return ET.parse(file_path).getroot()
        except (ET.ParseError, FileNotFoundError) as e:
            self.logger.error(f"Failed to parse XML file {file_path}: {e}")
            return None
    
    def element_to_dict(self, element: ET.Element) -> Dict[str, Any]:
        """将XML元素转换为字典"""
        result = {}
        
        # 添加属性
        if element.attrib:
            result['attributes'] = element.attrib
        
        # 添加文本内容
        if element.text and element.text.strip():
            result['text'] = element.text.strip()
        
        # 处理子元素
        children = {}
        for child in element:
            child_data = self.element_to_dict(child)
            
            # 如果多个同名元素，转换为列表
            if child.tag in children:
                if not isinstance(children[child.tag], list):
                    children[child.tag] = [children[child.tag]]
                children[child.tag].append(child_data)
            else:
                children[child.tag] = child_data
        
        if children:
            result['children'] = children
        
        return {element.tag: result}
    
    def xml_to_dict(self, xml_content: str) -> Optional[Dict[str, Any]]:
        """将XML转换为字典"""
        root = self.parse_xml(xml_content)
        if root is None:
            return None
        return self.element_to_dict(root)
    
    def dict_to_xml(self, data: Dict[str, Any], root_tag: str = 'root') -> str:
        """将字典转换为XML"""
        def build_element(tag, value):
            element = ET.Element(tag)
            
            if isinstance(value, dict):
                # 处理属性
                if 'attributes' in value:
                    for attr_key, attr_value in value['attributes'].items():
                        element.set(attr_key, str(attr_value))
                
                # 处理文本
                if 'text' in value:
                    element.text = str(value['text'])
                
                # 处理子元素
                if 'children' in value:
                    for child_tag, child_value in value['children'].items():
                        if isinstance(child_value, list):
                            for item in child_value:
                                element.append(build_element(child_tag, item))
                        else:
                            element.append(build_element(child_tag, child_value))
            else:
                element.text = str(value)
            
            return element
        
        root_element = build_element(root_tag, data)
        return self.element_to_string(root_element)
    
    def element_to_string(self, element: ET.Element, pretty: bool = True) -> str:
        """将元素转换为字符串"""
        try:
            if pretty:
                self._indent(element)
            
            rough_string = ET.tostring(element, encoding='unicode')
            return rough_string
        except Exception as e:
            self.logger.error(f"Failed to convert element to string: {e}")
            return ""
    
    def _indent(self, element: ET.Element, level: int = 0):
        """美化XML输出（添加缩进）"""
        indent = "\n" + level * "  "
        
        if len(element):
            if not element.text or not element.text.strip():
                element.text = indent + "  "
            if not element.tail or not element.tail.strip():
                element.tail = indent
            
            for child in element:
                self._indent(child, level + 1)
            
            if not child.tail or not child.tail.strip():
                child.tail = indent
        else:
            if level and (not element.tail or not element.tail.strip()):
                element.tail = indent
    
    def find_elements(self, xml_content: str, xpath: str) -> List[ET.Element]:
        """使用XPath查找元素"""
        root = self.parse_xml(xml_content)
        if root is None:
            return []
        return root.findall(xpath)
    
    def get_element_text(self, xml_content: str, xpath: str, default: str = '') -> str:
        """获取元素的文本内容"""
        elements = self.find_elements(xml_content, xpath)
        if elements and elements[0].text:
            return elements[0].text.strip()
        return default
    
    def get_element_attribute(self, xml_content: str, xpath: str, 
                            attribute: str, default: str = '') -> str:
        """获取元素的属性值"""
        elements = self.find_elements(xml_content, xpath)
        if elements and attribute in elements[0].attrib:
            return elements[0].attrib[attribute]
        return default
    
    def validate_xml(self, xml_content: str, schema_path: str = None) -> bool:
        """验证XML（基本验证）"""
        try:
            ET.fromstring(xml_content)
            return True
        except ET.ParseError:
            return False
    
    def create_xml_document(self, root_tag: str, **kwargs) -> ET.Element:
        """创建XML文档"""
        root = ET.Element(root_tag)
        
        for key, value in kwargs.items():
            if isinstance(value, dict):
                child = self.create_xml_document(key, **value)
                root.append(child)
            else:
                child = ET.SubElement(root, key)
                child.text = str(value)
        
        return root
    
    def save_xml(self, element: ET.Element, file_path: str, pretty: bool = True) -> bool:
        """保存XML到文件"""
        try:
            xml_content = self.element_to_string(element, pretty)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(xml_content)
            return True
        except Exception as e:
            self.logger.error(f"Failed to save XML to {file_path}: {e}")
            return False
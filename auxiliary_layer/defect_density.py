 
import json
import os
from typing import Dict, List

class DefectDensity:
    def __init__(self, defect_data_path, code_lines_metrics_path):
        """初始化缺陷密度计算器
        
        Args:
            defect_data_path: 缺陷数据文件路径（JSON格式，含缺陷列表）
            code_lines_metrics_path: 代码行数统计文件路径（JSON格式）
        """
        self.defect_data_path = defect_data_path
        self.code_lines_metrics_path = code_lines_metrics_path
    
    def load_defect_data(self) -> List[Dict]:
        """加载缺陷数据"""
        if not os.path.exists(self.defect_data_path):
            raise FileNotFoundError(f"缺陷数据文件不存在: {self.defect_data_path}")
        with open(self.defect_data_path, "r") as f:
            return json.load(f)
    
    def load_code_lines(self) -> Dict:
        """加载代码行数统计"""
        if not os.path.exists(self.code_lines_metrics_path):
            raise FileNotFoundError(f"代码行数文件不存在: {self.code_lines_metrics_path}")
        with open(self.code_lines_metrics_path, "r") as f:
            return json.load(f)
    
    def calculate(self) -> Dict:
        """计算缺陷密度（公式：缺陷数 / 千行代码）"""
        defects = self.load_defect_data()
        code_metrics = self.load_code_lines()
        
        total_defects = len(defects)
        total_lines = sum(code_metrics.values())  # 所有模块行数总和
        
        defect_density = (total_defects / total_lines) * 1000 if total_lines > 0 else 0.0
        
        result = {
            "total_defects": total_defects,
            "total_lines_of_code": total_lines,
            "defect_density": round(defect_density, 2)  # 保留两位小数
        }
        print(f"缺陷密度结果: {result}")
        return result

# 示例：计算缺陷密度
if __name__ == "__main__":
    dd = DefectDensity(
        defect_data_path="./data/defects.json",   # 示例缺陷数据
        code_lines_metrics_path="./data/code_lines.json"  # 示例代码行数统计
    )
    dd.calculate()
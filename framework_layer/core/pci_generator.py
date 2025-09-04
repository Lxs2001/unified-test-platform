 
import random
import logging
from typing import Optional

class PCIGenerator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # 示例卡号前缀（不同卡组织）
        self.card_prefixes = {
            "visa": ["411111", "401288"],
            "mastercard": ["555555", "510510"],
            "amex": ["378282", "371449"]
        }

    def generate_card_number(self, brand: str = "visa", length: int = 16) -> str:
        """生成符合Luhn算法的信用卡号"""
        if brand not in self.card_prefixes:
            self.logger.warning(f"不支持的卡品牌: {brand}，使用Visa默认前缀")
            brand = "visa"
        
        prefix = random.choice(self.card_prefixes[brand])
        # 生成前缀后到指定长度-1的数字
        remaining_length = length-len(prefix)-1
        body = "".join([str(random.randint(0, 9)) for _ in range(remaining_length)])
        partial_number = prefix + body
        
        # 计算Luhn校验位
        check_digit = self._calculate_luhn_check_digit(partial_number)
        return partial_number + str(check_digit)

    def _calculate_luhn_check_digit(self, number: str) -> int:
        """计算Luhn算法的校验位"""
        digits = [int(d) for d in number]
        odd_digits = digits[-1::-2]
        even_digits = digits[-2::-2]
        total = sum(odd_digits) + sum(sum(divmod(d * 2, 10)) for d in even_digits)
        return (10-total % 10) % 10

    def generate_cvv(self, brand: str = "visa") -> str:
        """生成CVV码（Visa/Mastercard: 3位；Amex: 4位）"""
        return "".join([str(random.randint(0, 9)) for _ in range(4 if brand.lower() == "amex" else 3)])

    def generate_expiry_date(self, years_ahead: int = 5) -> str:
        """生成有效期（MM/YY格式）"""
        from datetime import datetime
        now = datetime.now()
        year = now.year + random.randint(0, years_ahead)
        month = random.randint(1, 12)
        return f"{month:02d}/{year % 100:02d}"
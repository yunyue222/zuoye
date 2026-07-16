# goods/milk_cap.py - 奶盖茶子类
# 继承BaseDrink，实现奶盖茶专属优惠：购买2杯及以上立减3元
import sys
import os
# 适配路径，保证能导入父类和工具
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from goods.base_drink import BaseDrink

class MilkCapTea(BaseDrink):
    def __init__(self, name: str, price: float, milk_cap_cost: float):
        super().__init__(name, price)
        # 奶盖单杯成本实例属性
        self.__milk_cap_cost = milk_cap_cost

    def get_milk_cap_cost(self) -> float:
        """获取奶盖的单杯价格"""
        return self.__milk_cap_cost

    def get_final_price(self, buy_num: int) -> float:
        """计算奶盖茶最终价格：2杯及以上立减3元，叠加门店基础折扣"""
        origin_total = self.price * buy_num
        discount_total = origin_total * self.shop_discount
        # 满足2杯及以上立减3元
        if buy_num >= 2:
            discount_total -= 3
        return round(discount_total, 2)

    def print_ticket(self, buy_num: int):
        """重写小票打印，展示奶盖专属优惠"""
        pay_total = self.get_final_price(buy_num)
        print("==========消费小票==========")
        print(f"饮品：{self.name}")
        print(f"单品原价：{self.price}元 | 购买数量：{buy_num}")
        print(f"奶盖单杯成本：{self.get_milk_cap_cost()}元")
        if buy_num >= 2:
            print("专属优惠：满2杯立减3元 + 门店通用折扣")
        else:
            print("专属优惠：门店通用折扣（满2杯可减3元）")
        print(f"应付总价：{pay_total}元")

# 测试代码
if __name__ == "__main__":
    # 实例化奶盖茶：名称、饮品单价、奶盖成本
    milk_tea = MilkCapTea("海盐芝士奶盖茶", 14, 3.5)
    # 测试买2杯（触发立减3元）
    print("=====购买2杯测试=====")
    milk_tea.print_ticket(2)
    # 测试买1杯（不触发立减）
    print("\n=====购买1杯测试=====")
    milk_tea.print_ticket(1)
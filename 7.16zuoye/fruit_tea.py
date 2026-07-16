# goods/fruit_tea.py - 果茶子类
# 继承BaseDrink，实现果茶专属优惠：全场折扣基础上额外95折
import sys
import os

# 项目路径适配，保证导入父类正常
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from goods.base_drink import BaseDrink


class FruitTea(BaseDrink):
    def __init__(self, name: str, price: float):
        super().__init__(name, price)

    def get_final_price(self, buy_num: int) -> float:
        """计算果茶最终价格，基础折扣后叠加95折"""
        total_origin = self.price * buy_num
        total_after_discount = total_origin * self.shop_discount * 0.95
        return round(total_after_discount, 2)

    def print_ticket(self, buy_num: int):
        """重写打印小票方法，展示果茶专属优惠"""
        pay_total = self.get_final_price(buy_num)
        print("==========消费小票==========")
        print(f"饮品名称：{self.name}")
        print(f"单价：{self.price}元 | 购买数量：{buy_num}")
        print("优惠说明：门店通用折扣 + 果茶专属95折")
        print(f"实付总价：{pay_total}元")


# 测试代码
if __name__ == "__main__":
    # 实例化果茶
    fruit_drink = FruitTea("杨枝甘露", 16)
    # 打印2杯的小票
    fruit_drink.print_ticket(2)
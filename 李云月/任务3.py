import asyncio
import time

# 1. 基类 AIModel
class AIModel:
    async def predict(self, input_data):
        raise NotImplementedError("子类必须实现predict方法")

# 2. 文本模型子类
class TextModel(AIModel):
    async def predict(self, input_data):
        await asyncio.sleep(1)
        return f"文本结果:{input_data}"

# 3. 图像模型子类
class ImageModel(AIModel):
    async def predict(self, input_data):
        await asyncio.sleep(2)
        return f"图像结果:{input_data}"

# 4. 用户请求函数
async def user_request(user, model, input_data):
    start = time.time()
    result = await model.predict(input_data)
    cost = time.time() - start
    print(f"用户{user} | 单次耗时：{cost:.2f}s | {result}")
    return {"user": user, "model": model.__class__.__name__, "cost": cost, "result": result}

# 主并发入口
async def main():
    # 初始化模型
    text_mod = TextModel()
    img_mod = ImageModel()
    start_total = time.time()
    # 4个请求：2文本、2图像
    task_list = [
        user_request("U1", text_mod, "我爱python"),
        user_request("U2", text_mod, "异步编程"),
        user_request("U3", img_mod, "cat.jpg"),
        user_request("U4", img_mod, "dog.png")
    ]
    all_res = await asyncio.gather(*task_list)
    total_cost = time.time() - start_total
    print(f"\n===== 全部请求完成，全局总耗时：{total_cost:.2f}s =====")
    print("所有请求返回数据：", all_res)

if __name__ == "__main__":
    asyncio.run(main())
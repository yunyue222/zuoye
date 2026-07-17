import asyncio
import time
async def greet(name,delay):
    await asyncio.sleep(delay)
    print("Hello,{name}!")
    return name
async def main():
    start = time.time()
    result = await asyncio.gather(
        greet("Alice",1),
        greet("Bob",2),
        greet("Carol",3),
    )
    end = time.time()
    print(result)
    print(f"耗时：{end - start}秒")
asyncio.run(main())
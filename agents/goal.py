# 导入必要的模块
import asyncio
import ollama

# 定义基于目标的代理
async def goal_based_agent(inventory_level, target_range):
    # 打印当前库存水平和目标范围
    print(f"Current inventory level: {inventory_level}, Target range: {target_range}")
    
    if inventory_level < target_range[0]:
        # 如果库存低于目标下限，则计算订购数量
        order_quantity = target_range[0] - inventory_level
        print(f"Inventory level is below target. Ordering {order_quantity} units...")
        client = ollama.AsyncClient()
        try:
            message = {
                "role": "user",
                "content": f"Pretend to have ordered {order_quantity} widgets automatically from the supplier. You can make up any missing values except {order_quantity}."
            }
            response = await client.chat(
                model="llama3.2",
                messages=[message],
                stream=False
            )
            print("Order placed:", response["message"]["content"])
        finally:
            pass
    elif inventory_level > target_range[1]:
        # 如果库存高于目标上限，则计算多余数量并打折
        excess_quantity = inventory_level - target_range[1]
        print(f"Inventory level is above target. Discounting {excess_quantity} units...")
        client = ollama.AsyncClient()
        try:
            message = {
                "role": "user",
                "content": f"Create a sales ad for a discount on {excess_quantity} widgets. Mention a limited-time offer and a discount price."
            }
            response = await client.chat(
                model="llama3.2",
                messages=[message],
                stream=False
            )
            print("Sales Ad:", response["message"]["content"])
        finally:
            pass
    else:
        # 库存水平在目标范围内，无需行动
        print("Inventory level is within target range. No action needed.")

# 示例用法
async def main():
    # 获取用户输入的库存水平和目标范围
    inventory_level = int(input("Enter the current inventory level: "))
    target_range = (int(input("Enter the lower bound of the target range: ")), int(input("Enter the upper bound of the target range: ")))
    await goal_based_agent(inventory_level, target_range)

asyncio.run(main())

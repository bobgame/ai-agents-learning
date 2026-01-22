# 导入必要的模块
import os  # 用于操作系统相关功能，如文件存在检查
import json  # 用于JSON数据的序列化和反序列化
import re  # 用于正则表达式匹配
import requests  # 用于发送HTTP请求
from smolagents import CodeAgent, LiteLLMModel, tool  # 从smolagents库导入代理、模型和工具装饰器

# -----------------------------------------------------------------------------
# 内存持久化（包含历史记录）
# -----------------------------------------------------------------------------
MEMORY_FILE = "currency_memory.json"  # 定义内存文件的名称

def load_memory():
    """从磁盘加载内存，如果缺少历史记录则初始化。"""
    if os.path.exists(MEMORY_FILE):  # 检查内存文件是否存在
        mem = json.load(open(MEMORY_FILE))  # 加载JSON文件
        # 确保历史记录键存在
        if "history" not in mem:  # 如果没有历史记录键
            mem["history"] = []  # 初始化为空列表
        return mem  # 返回内存数据
    # 默认内存结构
    return {"last_amount": None, "last_from": None, "last_to": None, "history": []}  # 返回默认字典

def save_memory(mem):
    """将内存（包括历史记录）持久化回磁盘。"""
    with open(MEMORY_FILE, "w") as f:  # 以写入模式打开文件
        json.dump(mem, f)  # 将内存数据写入JSON文件

memory = load_memory()  # 加载内存数据

# -----------------------------------------------------------------------------
# SMOLAGENTS 工具
# -----------------------------------------------------------------------------

# 从URL获取汇率的工具
@tool  # 装饰器，将函数注册为工具
def fetch_live_rate(from_currency: str, to_currency: str) -> float:
    """
    Retrieve a live exchange rate from the fawazahmed0 Exchange API.

    Args:
        from_currency (str): 3-letter source code, e.g. "USD"
        to_currency   (str): 3-letter target code, e.g. "EUR"

    Returns:
        float: Target units per one source unit.

    Raises:
        RuntimeError: if the rate cannot be fetched.
    """
    base = from_currency.lower()  # 将源货币转换为小写
    target = to_currency.lower()  # 将目标货币转换为小写
    urls = [  # 定义API URL列表
        f"https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest"
        f"/v1/currencies/{base}.json",
        f"https://latest.currency-api.pages.dev"
        f"/v1/currencies/{base}.json"
    ]
    for url in urls:  # 遍历URL列表
        try:
            resp = requests.get(url, timeout=5)  # 发送GET请求，超时5秒
            resp.raise_for_status()  # 检查响应状态
            data = resp.json()  # 解析JSON响应
            rates = data.get(base, {})  # 获取汇率数据
            if target in rates:  # 如果目标货币在汇率中
                return rates[target]  # 返回汇率
        except Exception:  # 捕获异常
            continue  # 继续下一个URL
    raise RuntimeError(f"无法从 {from_currency} 获取到 {to_currency} 的汇率")  # 引发运行时错误

# 执行基本计算的工具
@tool  # 装饰器，将函数注册为工具
def calculate(expression: str) -> float:
    """
    Evaluate a basic arithmetic expression safely.

    Args:
        expression (str): e.g. "100 * 0.85"

    Returns:
        float: numeric result.

    Raises:
        RuntimeError: if the expression is invalid.
    """
    try:
        return eval(expression, {"__builtins__": {}})  # 安全评估表达式
    except Exception as e:  # 捕获异常
        raise RuntimeError(f"计算错误: {e}")  # 引发运行时错误

# -----------------------------------------------------------------------------
# 代理配置
# -----------------------------------------------------------------------------

model = LiteLLMModel(  # 创建LiteLLM模型实例
    model_id="ollama_chat/llama3.2",  # 模型ID
    api_base="http://localhost:11434",  # API基础URL
    num_ctx=4096,  # 上下文长度
    temperature=0.0,  # 温度设置为0以确保确定性工具使用
)

agent = CodeAgent(  # 创建代码代理实例
    tools=[fetch_live_rate, calculate],  # 工具列表
    model=model,  # 使用的模型
    add_base_tools=False  # 不添加基础工具
)

# -----------------------------------------------------------------------------
# 查询解析 + 从内存填充
# -----------------------------------------------------------------------------

def parse_and_fill(query: str):
    """
    Parse user input and fill missing pieces from memory.
    Supports:
      1. "Convert 100 USD to EUR"              → amt, src, tgt
      2. "400 JPY" or "Convert 400 JPY"         → amt, new src, reuse last_to
      3. "Convert 400 to GBP"                  → amt, reuse last_from, new tgt
      4. "200" or "Convert 200"                 → amt only, reuse both last_from & last_to
    Updates memory on success.
    """
    q = query.strip()  # 去除查询字符串的空白字符
    amt = frm = to = None  # 初始化变量

    # 1) 完整形式: 金额 + 源 + "to" + 目标
    m1 = re.match(r"(?:Convert\s+)?([\d.]+)\s*([A-Za-z]{3})\s+to\s+([A-Za-z]{3})$", q, re.IGNORECASE)  # 正则匹配
    if m1:  # 如果匹配
        amt, frm, to = m1.group(1), m1.group(2).upper(), m1.group(3).upper()  # 提取金额、源、目标
    else:
        # 2) 金额 + 源仅
        m2 = re.match(r"(?:Convert\s+)?([\d.]+)\s*([A-Za-z]{3})$", q, re.IGNORECASE)  # 正则匹配
        if m2:  # 如果匹配
            amt, frm = m2.group(1), m2.group(2).upper()  # 提取金额、源
            to = memory["last_to"]  # 从内存获取上次目标

        # 3) 金额 + "to" + 目标仅
        m3 = re.match(r"(?:Convert\s+)?([\d.]+)\s+to\s+([A-Za-z]{3})$", q, re.IGNORECASE)  # 正则匹配
        if m3:  # 如果匹配
            amt, to = m3.group(1), m3.group(2).upper()  # 提取金额、目标
            frm = memory["last_from"]  # 从内存获取上次源

        # 4) 金额仅
        m4 = re.match(r"(?:Convert\s+)?([\d.]+)$", q, re.IGNORECASE)  # 正则匹配
        if m4:  # 如果匹配
            amt = m4.group(1)  # 提取金额
            frm = memory["last_from"]  # 从内存获取上次源
            to  = memory["last_to"]  # 从内存获取上次目标

    if not (amt and frm and to):  # 如果缺少必要信息
        raise ValueError(  # 引发值错误
            "无法解析查询。示例:\n"
            "  • Convert 100 USD to EUR\n"
            "  • 400 JPY\n"
            "  • Convert 400 to GBP\n"
            "  • 200"
        )

    # 持久化新上下文
    memory.update({"last_amount": amt, "last_from": frm, "last_to": to})  # 更新内存
    save_memory(memory)  # 保存内存
    return amt, frm, to  # 返回金额、源、目标

# -----------------------------------------------------------------------------
# 交互循环 + 历史记录显示
# -----------------------------------------------------------------------------

if __name__ == "__main__":  # 如果作为主程序运行
    banner = (  # 定义横幅字符串
        "货币转换代理与内存和历史记录\n"
        "(输入 'exit' 退出, 'history' 显示过去转换)\n"
    )
    print(banner)  # 打印横幅

    while True:  # 无限循环
        user_input = input("输入转换查询: ").strip()  # 获取用户输入并去除空白
        low = user_input.lower()  # 转换为小写

        # 处理特殊命令 - 退出和历史记录

        if low in ("exit", "quit"):  # 如果是退出命令
            print("再见!")  # 打印再见
            break  # 退出循环
        if low in ("history", "show history"):  # 如果是历史记录命令
            if not memory["history"]:  # 如果没有历史记录
                print("还没有转换历史记录。\n")  # 打印提示
            else:
                print("转换历史记录:")  # 打印标题
                for entry in memory["history"]:  # 遍历历史记录
                    print(f"  • {entry['query']} → {entry['result']:.2f}")  # 打印每条记录
                print()  # 打印空行
            continue  # 继续循环

        # 正常转换请求
        
        try:
            amt, frm, to = parse_and_fill(user_input)  # 解析并填充查询
            prompt = f"Convert {amt} {frm} to {to}"  # 创建提示

            # 运行代理 (LLM 将调用 fetch_live_rate & calculate)
            result = agent.run(prompt)  # 运行代理

            # 存储并持久化此交互
            memory["history"].append({"query": user_input, "amount": amt,
                                      "from": frm, "to": to, "result": float(result)})  # 添加到历史记录
            save_memory(memory)  # 保存内存

            # 友好输出
            print(f"{amt} {frm} 大约是 {float(result):.2f} {to}。\n")  # 打印结果

        except Exception as e:  # 捕获异常
            print(f"错误: {e}\n")  # 打印错误

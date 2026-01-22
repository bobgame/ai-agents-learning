# weather-agent with TAO – AI-driven tool selection + interactive loop + full tracing

# 这是一个天气代理程序，使用TAO（Thought-Action-Observation）循环让AI自主选择工具并获取天气信息。

import json
import requests
import textwrap
import time
from langchain_ollama import ChatOllama

# ── 1. Open-Meteo weather-code lookup ──────────────────────────────────────
# Open-Meteo API 的天气代码映射字典，将数字代码转换为描述性字符串
WEATHER_CODES = {
    0:  "Clear sky",                     1:  "Mainly clear",
    2:  "Partly cloudy",                 3:  "Overcast",
    45: "Fog",                           48: "Depositing rime fog",
    51: "Light drizzle",                 53: "Moderate drizzle",
    55: "Dense drizzle",                 56: "Light freezing drizzle",
    57: "Dense freezing drizzle",        61: "Slight rain",
    63: "Moderate rain",                 65: "Heavy rain",
    66: "Light freezing rain",           67: "Heavy freezing rain",
    71: "Slight snow fall",              73: "Moderate snow fall",
    75: "Heavy snow fall",               77: "Snow grains",
    80: "Slight rain showers",           81: "Moderate rain showers",
    82: "Violent rain showers",          85: "Slight snow showers",
    86: "Heavy snow showers",            95: "Thunderstorm",
    96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}

# ── 2. Tools ───────────────────────────────────────────────────────────────
# 定义工具函数
def get_weather(lat: float, lon: float) -> dict:
    # 获取指定经纬度的今日天气预报
    """
    Return today's forecast:
        { "high": °C, "low": °C, "conditions": str }
    """
    # 构建API URL
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&daily=weathercode,temperature_2m_max,temperature_2m_min"
        "&forecast_days=1&timezone=auto"
    )

    # 重试机制，最多3次
    max_retries = 3
    for attempt in range(max_retries):
        try:
            # 发送HTTP请求获取天气数据
            r = requests.get(url, timeout=15)
            r.raise_for_status()
            # 解析JSON响应中的每日数据
            daily = r.json()["daily"]
            return {
                "high":       daily["temperature_2m_max"][0],
                "low":        daily["temperature_2m_min"][0],
                "conditions": WEATHER_CODES.get(daily["weathercode"][0], "Unknown"),
            }
        except (requests.Timeout, requests.ConnectionError) as e:
            if attempt == max_retries - 1:
                raise  # Re-raise on final attempt
            print(f"  ⚠️  Retry {attempt + 1}/{max_retries - 1} after timeout...")
            time.sleep(2)  # Wait 2 seconds before retrying

# ── 3. Tool registry ────────────────────────────────────────────────────────
# 工具注册表，映射工具名称到函数
TOOLS = {
    "get_weather": get_weather,
}

# ── 4. LLM client ───────────────────────────────────────────────────────────
# 初始化大语言模型客户端，使用llama3.2模型，温度设为0.0以确保确定性
llm = ChatOllama(model="llama3.2", temperature=0.0)

# ── 5. System prompt ────────────────────────────────────────────────────────
# 系统提示，定义AI的行为和工具使用格式
SYSTEM = textwrap.dedent("""
You are a weather agent with one tool:

get_weather(lat:float, lon:float)
    → {"high": float, "low": float, "conditions": str}
    Returns today's weather forecast with temperatures in Celsius

You MUST follow this exact format. Do NOT add extra text or explanations.

To use the tool, output EXACTLY this format:
Thought: <your reasoning>
Action: get_weather
Args: {"lat": <latitude>, "lon": <longitude>}

Example:
Thought: I need to get weather for London at coordinates 51.5074, -0.1278
Action: get_weather
Args: {"lat": 51.5074, "lon": -0.1278}

When you have the information needed to answer, output:
Thought: <your reasoning>
Final: <complete natural language answer - NO Thought/Action/Args format here>

Example of Final:
Thought: I now have the weather data for London
Final: Today in London will be Slight rain showers with a high of 12.7°C and a low of 8.6°C.

CRITICAL RULES:
1. Follow the format EXACTLY - every response must start with "Thought:"
2. NEVER make up or hallucinate tool results
3. After outputting Action/Args, STOP and wait for Observation
4. Only proceed after you receive the actual Observation
5. After "Final:" output ONLY plain text - do NOT use Thought/Action/Args format
""").strip()

# ── 6. TAO run helper ───────────────────────────────────────────────────────
def run(question: str) -> str:
    # 执行TAO循环，让AI决定调用哪些工具
    """Execute the TAO loop, letting the AI decide which tools to call."""
    # 初始化消息列表
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user",   "content": question},
    ]

    print("\n--- Thought → Action → Observation loop ---\n")

    max_iterations = 5  # Safety limit
    for i in range(max_iterations):
        # 获取AI的下一步
        reply = llm.invoke(messages)
        response = reply.content.strip()
        print(response + "\n")

        # 检查AI是否完成
        if "Final:" in response:
            # 提取并返回最终答案
            final = response.split("Final:")[1].strip()
            return final

        # 解析并执行工具调用
        if "Action:" in response and "Args:" in response:
            try:
                # 提取动作和参数
                action_line = response.split("Action:")[1].split("\n")[0].strip()
                args_text = response.split("Args:")[1].split("\n")[0].strip()

                # 获取工具函数
                tool_name = action_line
                tool_func = TOOLS.get(tool_name)

                if tool_func is None:
                    print(f"⚠️  Unknown tool: '{tool_name}'\n")
                    print(f"Available tools: {list(TOOLS.keys())}\n")
                    break

                # 解析参数并调用工具
                args = json.loads(args_text)
                observation = tool_func(**args)
                print(f"Observation: {observation}\n")

                # 添加到对话历史
                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "user", "content": f"Observation: {observation}"})
            except json.JSONDecodeError as e:
                print(f"⚠️  Failed to parse Args as JSON: {e}\n")
                print(f"Args text was: {args_text}\n")
                break
            except Exception as e:
                print(f"⚠️  Error executing tool: {e}\n")
                break
        else:
            print("⚠️  AI response missing Action/Args format\n")
            print(f"Expected format:\nThought: ...\nAction: <tool_name>\nArgs: <json>\n")
            print(f"Got:\n{response[:200]}...\n")
            break

    return "Sorry, I couldn't complete the task."

# ── 7. Interactive loop ────────────────────────────────────────────────────
if __name__ == "__main__":
    # 交互式循环，用户输入地点获取天气
    print("Weather-forecast agent (type 'exit' to quit)\n")
    while True:
        loc = input("Location (or 'exit'): ").strip()
        if loc.lower() == "exit":
            print("Goodbye!")
            break

        # 构建查询问题
        query = f"What is the predicted weather today for {loc}?"

        try:
            answer = run(query)
            print(f"\n✓ {answer}\n")
        except Exception as e:
            print(f"⚠️  Error: {e}\n")
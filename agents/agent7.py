# 导入必要的模块
import pandas as pd
import json
import litellm

# ── 模型配置 ──
MODEL = "ollama/llama3.2"

# ── 颜色助手 ──
BLUE = "\033[94m"    # 用户
BRIGHT_GREEN = "\033[92m"  # 动作
BRIGHT_RED = "\033[91m"   # 思考
BOLD_CYAN = "\033[1;96m"   # 代理
RESET = "\033[0m"
# ── 工具：加载办公室数据 ────────────────────────────────

# ── 工具：使用规范查询字符串分析 ───────────

# ── LLM规划器：将查询规范化为规范形式 ──
def llm_decide_next_action(user_query: str, memory: list, data_loaded: bool) -> str:
    # 使用LLM决定下一个动作
    history = "\n".join([f"User: {m['user']}\nAgent: {m['agent']}" for m in memory])
    prompt = f"""
You are a helpful AI assistant for analyzing office data.

Your job is to plan tool calls based on user requests.


Conversation so far:
{history}

The user asks: "{user_query}"
You {"already have" if data_loaded else "do not have"} the data loaded.
"""


# ── 主代理循环 ──
def main():
    # 主代理循环函数
    data_loaded = False
    data = None
    memory = []

    print("Office Data Agent is ready — type a question or 'exit' to quit.\n")

    while True:
        user_query = input(f"{BLUE}\nUser ➔ {RESET}").strip()
        if user_query.lower() in ["exit", "quit"]:
            print("Goodbye.")
            break

        current_query = user_query

        while True:
            # 调用LLM决定下一个动作
            llm_response = llm_decide_next_action(current_query, memory, data_loaded)

            try:
                plan = json.loads(llm_response)
            except json.JSONDecodeError:
                print(f"{BOLD_CYAN}\nAgent ➔ Sorry, I couldn't understand the plan.{RESET}")
                break

            print(f"\n{BRIGHT_RED}Thought: {plan['thought']}{RESET}")
            action = plan["action"]


            else:
                print(f"{BOLD_CYAN}\nAgent ➔ Unknown action.{RESET}")
                break

if __name__ == "__main__":
    main()

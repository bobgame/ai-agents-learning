# 导入必要的模块
import os
from typing import List, TypedDict, Literal
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler

# 设置Ollama LLM
llm = ChatOllama(
    model="llama3.2",
    callbacks=[StreamingStdOutCallbackHandler()],
    temperature=0.2,
    verbose=True
)

# 定义用于结构化输出的模式，作为路由逻辑

# 定义图的状态

# 为每个任务定义节点
    
    # 解析结果以确定任务

# 定义条件边函数用于路由

# 添加边

# 编译工作流
chain = workflow.compile()

# 示例用法
inputs = {
    "messages": [
        HumanMessage(content="Translate 'Hello, how are you?' to French."),
        HumanMessage(content="Calculate 15 * 7 + 22"),
        HumanMessage(content="Define the term 'photosynthesis'.")
    ]
}

for message in inputs["messages"]:
    # 使用适当的初始状态结构调用工作流
    initial_state = {"messages": [message], "task": "", "response": ""}
    
    # 运行工作流并捕获结果
    result = chain.invoke(initial_state)
    
    print(f"\nInput: {message.content}")
    
    # 安全访问键，以防数据缺失
    response = result.get("response", "[No response generated]")
    
    print(f"Task: {result['task']}")
    print(f"Response: {response}\n")


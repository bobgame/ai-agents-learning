# 导入必要的模块
import json
import ollama
import os
import re
from crewai import Crew, Task, Agent
from langchain_openai import ChatOpenAI

# 设置环境变量
os.environ["OPENAI_API_KEY"] = "testapikey"

# 使用轻量级LLM模型，针对CPU优化
ollama_llm = ChatOpenAI(
    model="ollama/llama3.2",
    base_url="http://localhost:11434"
)

# 模拟预订航班的函数
def book_flight(flight_number: str):
    print(f"Booking flight {flight_number}...")
    return json.dumps({"status": "confirmed", "flight_number": flight_number})

# 定义AI代理

booking_agent = Agent(
    role="Airline Booking Assistant",
    goal="Help users book flights efficiently.",
    backstory="You are an expert airline booking assistant, providing the best booking options with clear information.",
    verbose=True,
    llm=ollama_llm,
)

# 新代理用于旅行规划任务
travel_agent = Agent(
    role="Travel Assistant",
    goal="Assist in planning and organizing travel details.",
    backstory="You are skilled at planning and organizing travel itineraries efficiently.",
    verbose=True,
    llm=ollama_llm,
)

# 新代理用于客户服务任务
customer_service_agent = Agent(
    role="Customer Service Representative",
    goal="Provide excellent customer service by handling user requests and presenting options.",
    backstory="You are skilled at providing customer support and ensuring user satisfaction.",
    verbose=True,
    llm=ollama_llm,
)

# 定义任务及其预期输出
# 创建任务以使用LLM提取旅行详情（来源、目的地、日期）
extract_travel_info_task = Task(
    description=(
        "Extract destination and date from {user_request}"
       # "Return your result as a JSON object formatted as: "
       # "{\"destination\": \"<destination>\", \"date\": \"<date>\"}."
    ),
    agent=customer_service_agent,
    expected_output="A JSON object containing 'destination', and 'date'."
)

# 创建任务以查找合适的航班
find_flights_task = Task(
    description="Find available flights for the extracted destination and date.",
    agent=travel_agent,
    expected_output="A JSON list of available flights, including flight number, airline, departure time, and price."
)

# 创建任务以呈现航班选项
present_flights_task = Task(
    description="Present flight options in a user-friendly format and ask the user to choose one. The list of flight should not be in JSON format and should have a number by each choice.",
    agent=customer_service_agent,
    expected_output="The selected flight number chosen by the user. If no response, just use 1."
)

# 创建任务以预订航班
book_flight_task = Task(
    description="Book the selected flight and confirm booking. If more than one option, just use the first one.",
    agent=booking_agent,
    function=lambda details: book_flight(details["flight_number"]),
    expected_output="A confirmation message with flight number and booking status.",
    verbose=True
)

# 创建Crew
crew = Crew(
    agents=[booking_agent, customer_service_agent, travel_agent],
    tasks=[extract_travel_info_task, find_flights_task, present_flights_task, book_flight_task],
    process="sequential",
    verbose=False
)

# 使用用户输入运行流程
user_input = "I need a flight to New York on December 11, 2025."
result = crew.kickoff(inputs={"user_request": user_input})
print("Confirmation:", result)

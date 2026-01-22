# AI 代理
## 课程实验
## 修订 4.04 - Lenovo 01/17/26

**如果还未完成，请先按照 `README.md` 中的启动说明进行操作！**

**注意：在 codespace 中复制粘贴可能需要使用键盘命令 - CTRL-C 和 CTRL-V。推荐使用 Chrome 浏览器。**

**实验 1 - 创建一个简单代理**

**目的：在本实验中，我们将学习代理的基本概念并观察工具调用方式。我们还将了解链式思维（Chain of Thought）提示如何与大型模型配合，以及 ReAct 代理如何进行推理与行动。**

---

**代理示例的功能**
- 使用本地由 Ollama 提供的 LLM（llama3.2）决定是否调用工具，并解释关于天气的自然语言查询。
- 从输入中提取坐标，向 Open-Meteo 查询天气数据。
- 使用 TAO 循环提供摘要天气预报。

**它展示的框架特性**
- 展示如何集成 **LangChain + Ollama** 驱动 LLM 推理。
- 演示带有 `Thought → Action → Observation` 步骤的 **Chain of Thought** 推理。
- 介绍使用 LLM 进行简单函数/工具调用。

---

### 步骤

1. 在我们的仓库中，有一组 Python 程序用于实验，主要位于 `agents` 子目录。在 codespace 底部的 **TERMINAL** 选项卡中切换到该目录。
```
cd agents
```

2. 本实验中，代理的大纲位于该目录下的 `agent1.py` 文件中。你可以点击 [**agents/agent1.py**](./agents/agent1.py) 查看，或在终端运行：

```
code agent1.py
```

3. 浏览该文件可以看到它列出了代理的执行步骤，但并没有完整代码。查看完后可通过点击标签上方的“X”关闭该文件。

![Agent code preview](./images/uaa3.png?raw=true "Agent code preview") 

4. 现在填充代码。为简化操作，已有完整代码放在另一个文件中，可将其合并到当前文件。终端运行：
```
code -d ../extra/lab1-code.txt agent1.py
```

5. 运行后编辑器会以并排视图显示完成版与 `agent1.py`，通过中间条的箭头逐段合并代码，逐一审阅并合并。

![Side-by-side merge](./images/uaa4.png?raw=true "Side-by-side merge") 

6. 合并完成后，文件应无差异。保存更改并关闭标签即可。

![Merge complete](./images/uaa5.png?raw=true "Merge complete") 

7. 使用下面命令运行代理：

```
python agent1.py
```

8. 代理启动后会提示输入地点（或输入 `exit` 退出）。在提示符下输入诸如 “Paris, France” 或 “London” 或 “Raleigh” 并回车，你将看到 `Thought -> Action -> Observation` 的循环过程，并能看到调用工具时传入的参数，最终会看到 AI 输出的友好天气摘要。（注意：首次加载模型可能较慢。）

![Agent run](./images/uaa7.png?raw=true "Agent run") 

9. 你可以继续输入其它地点或输入 `exit` 结束。注意 API 在短时间内可能有访问限制，偶尔会看到重试提示。

<p align="center">
**[本实验结束]**
</p>

**实验 2 - 探索 MCP**

**目的：本实验展示如何使用 MCP 标准化代理与工具的交互。**

---

**代理示例的功能**
- 使用 `FastMCP` 实现一个 **MCP 服务器**，暴露与天气相关的工具。
- 通过 MCP 客户端连接的代理使用 LLM 决定调用哪些 MCP 工具。
- 演示重试机制及工具调用失败时的稳健处理。

**它展示的框架特性**
- 展示 **FastMCP** 如何通过 JSON-RPC 简化工具接口定义。
- 清晰分离 **工具托管（服务器）** 与 **LLM 推理（客户端）**。
- 强调协议优先的设计思路以及错误处理。

---

### 步骤

1. 我们提供了部分实现的 MCP 服务器与使用 MCP 客户端的代理。通过“查看差异并合并”的方式来熟悉两者。先从服务器开始，运行：

```
code -d ../extra/lab2_mcp_server.txt mcp_server_v2.py
```

在差异中注意我们使用 `FastMCP`，用 `@mcp.tool` 装饰器标记 MCP 工具，并使用 `streamable-http` 传输协议。逐项审阅并合并后保存关闭。

![MCP server code](./images/aip19.png?raw=true "MCP server code") 

2. 构建完服务器后，运行：

```
python mcp_server_v2.py
```

你会看到类似截图的启动信息。

![MCP server start](./images/uaa8.png?raw=true "MCP server start") 

3. 该终端用于运行服务器，无法再用于其它命令。请打开第二个终端并分屏以运行客户端。在终端面板右上角点击加号旁的小箭头，选择“Split Terminal”。

![Opening a second terminal](./images/aip21.png?raw=true "Opening a second terminal") 

4. 我们还提供一个小工具来调用 MCP 的 `discover` 方法以列出服务器工具列表（仅作演示）。可查看或运行：

```
code ../scripts/discover_tools.py
python ../scripts/discover_tools.py
```

运行后会显示服务器上可用的工具列表。

![Discovering tools](./images/uaa9.png?raw=true "Discovering tools") 

5. 接着在第二个终端中查看并合并客户端代理差异：

```
code -d ../extra/lab2_mcp_agent.txt mcp_agent_v2.py
```

6. 审阅并合并后，注意其中驱动 LLM 的 System Prompt、与 `/mcp/` 端点的 MCP 客户端连接，以及对服务器工具的 MCP 调用。保存后运行客户端：

```
python mcp_agent_v2.py
```

（注意：首次加载模型可能耗时较久，可能需要几分钟。）

8. 代理启动后会等待你输入关于天气的位置查询，并显示 TAO 输出，同时你会在服务器终端看到 MCP 的连接与事件日志。示例提示：

```
What is the weather in New York?
```

![Agent using MCP client running](./images/uaa10.png?raw=true "Agent using MCP client running") 

9. 完成后，输入 `exit` 停止客户端，并用 CTRL-C 停止服务器。

<p align="center">
**[本实验结束]**
</p>

**实验 3 - 利用编码代理与记忆**

**目的：本实验展示代理如何通过生成代码解决问题并实现简单记忆功能（使用 smolagents 框架）。**

---

**代理示例的功能**
- 使用 SmolAgents 进行货币转换并记住历史转换记录。
- 接受不完整输入（例如 “convert 200”）并从记忆中补全缺失信息。
- 将记忆存储在本地 JSON 文件中以保持跨会话状态。

**它展示的框架特性**
- 介绍 **SmolAgents CodeAgent**（声明式、轻量的 ReAct 代理）。
- 演示 **@tool 装饰器**、确定性执行以及工具链调用。
- 展示可插拔的 **记忆支持**、自定义工具和对代理循环的精细控制。

---

### 步骤

1. 本实验包含一个简单的货币转换应用，接受如 “Convert 100 USD to EUR” 的提示，其中 `USD` = 美元，`EUR` = 欧元，并会记住先前的数值与操作。

2. 继续使用“查看差异并合并”方式来学习代码。运行：

```
code -d ../extra/curr_conv_agent.txt curr_conv_agent.py
```

该示例展示了多个 SmolAgents 特性：

- **@tool 装饰器** 将 Python 函数转为代理可调用的工具。
- **LiteLLMModel** 将本地 Ollama 的 llama3.2 作为推理引擎。
- **CodeAgent** 运行 ReAct 循环：思考（LLM）、行动（调用工具）、观察、重复。
- **记忆功能** 会记住当前值并以带历史记录的方式持久化到外部 JSON 文件。

![Code for memory agent](./images/aa68.png?raw=true "Code for memory agent") 

3. 合并并保存后，在终端运行代理：

```
python curr_conv_agent.py
```

4. 输入示例：

```
Convert 100 USD to EUR
```

5. 初次运行会较慢（加载 LLM），完成后你会看到输出示例。由于使用 `CodeAgent`，你可以看到它生成并执行的代码。首次运行通常需要几分钟。

![Running agent](./images/uaa11.png?raw=true "Running agent")   

6. 现在尝试一些部分输入以示范记忆功能，例如：

```
Convert 400 to JPY
Convert 200
```

你会看到代理利用之前记忆补全参数并给出最终答案。

![Running with partial inputs](./images/uaa12.png?raw=true "Running agent")  

7. 输入 `exit` 退出代理后，在终端查看存储的历史文件：

```
cat currency_memory.json
```

![Running with partial inputs](./images/aa72.png?raw=true "Running agent") 

8. 再次启动代理并输入 `history` 可查看持久化的历史记录，然后尝试查询，例如：

```
convert 300
```

代理会从历史中拾取缺失信息。

9. 完成后输入 `exit` 退出。

<p align="center">
**[本实验结束]**
</p>

**实验 4 - 在代理中使用 RAG（检索增强生成）**

**目的：探索代理如何利用外部数据源通过 RAG 提升能力。**

---

**代理示例的功能**
- 从 PDF 文件中读取、处理并存储公司办公室信息。
- 允许输入起始位置。
- 允许对目标位置（如某个办公室名称）提问。
- 将目标位置与 PDF 中的数据映射匹配（如果可能）。
- 使用来自 PDF 的目标信息或用户输入来：
  - 找出并提供该目的地的 3 个有趣事实
  - 计算从起始位置到目的地的距离
- 将起始位置储存在外部文件中
- 重复直到用户输入 `exit`

**它展示的框架特性**
- 展示 RAG 的实际应用：将用户输入映射到结构化的、已嵌入的知识库。

---

### 步骤

1. 本实验使用一个 PDF 文档作为 RAG 数据源，文件位于仓库的 [**data/offices.pdf**](./data/offices.pdf)。该 PDF 是一个虚构公司办公室信息的列表。

![Data pdf](./images/aa66.png?raw=true "Data pdf") 

2. 如前，使用“查看差异并合并”来学习代码。运行：

```
code -d ../extra/rag_agent.txt rag_agent.py
```

差异主要展示用于 RAG 的改动，包括向量数据库和检索到的文本片段处理。

![Code for rag agent](./images/aa65.png?raw=true "Code for rag agent") 

3. 合并并保存后，运行代理：

```
python rag_agent.py
```

4. 运行时代理会加载所需的嵌入组件并将文档存入向量数据库。随后你可以选择覆盖默认起始位置或保留默认值。当准备好时会出现 `User:` 提示，输入关于办公室的查询，例如：

```
Tell me about HQ
Tell me about the Southern office
```

5. 运行后你会看到一些内部处理信息（如 RAG 检索到的条目），代理会进行地理编码、计算距离、并用 LLM 生成城市的有趣事实，最终输出办公室位置的事实和距离信息。

![Running the RAG agent](./images/aa67.png?raw=true "Running the RAG agent") 

6. 起始位置会保存在 `user_starting_location.json`（同目录）中，如果你更改了起始位置，可查看该文件。

7. 初次运行后可尝试查询 PDF 中其它办公室或城市，输入 `exit` 关闭。

<p align="center">
**[本实验结束]**
</p>

**实验 5 - 与多个代理协同工作**

**目的：演示如何使用 CrewAI 将代理加入工作流。**

---

**代理示例的功能**
- 使用 **CrewAI** 构建包含多个代理（旅行、客服、预订）的工作流。
- 在专门代理间委派任务并协调。
- 模拟航班预订流程，从信息提取到确认。

**它展示的框架特性**
- 展示 **CrewAI 的结构化多代理规划**，每个代理拥有明确角色。
- 强调模块化：职责划分清晰、逻辑可复用。
- 演示代理间协调、任务分配与一致性的多代理协作。

---

### 步骤

1. 继续使用差异/合并方式构建代理代码。运行：

```
code -d ../extra/lab5-code.txt agent5.py
```

在 `agent5.py` 模板顶部已填入导入与 LLM 设置，并包含一个模拟的订票函数。底部包含输入与启动 Crew 的代码。我们需要补充任务并设置 Crew。

![Diffs](./images/aa23.png?raw=true "Diffs") 

2. 审阅并按段合并改动，注意 `booking_agent` 的出现。合并完成后保存。

![Merge complete](./images/aa24.png?raw=true "Merge complete") 

3. 运行代理查看工作流：

```
python agent5.py
```

（输出较多，运行可能需要一段时间。注意：无需人工选择航班，代理会自动完成。）

![Execution](./images/aa31.png?raw=true "Execution") 

4. 为优化职责划分，我们将添加两个代理：`travel_agent`（负责找航班）与 `customer_service_agent`（负责用户交互）。打开并编辑 `agent5.py`：

```
code agent5.py
```

5. 将单一 `booking_agent` 定义替换为三个代理定义（确保缩进正确）。示例替换块如下（请按说明复制粘贴替换）：

```
# Defines the AI agents

booking_agent = Agent(
    role="Airline Booking Assistant",
    /* Lines 426-429 omitted */
    llm=ollama_llm,
)

# New agent for travel planning tasks
travel_agent = Agent(
    role="Travel Assistant",
    /* Lines 435-438 omitted */
    llm=ollama_llm,
)

# New agent for customer service tasks
customer_service_agent = Agent(
    role="Customer Service Representative",
    /* Lines 444-447 omitted */
    llm=ollama_llm,
)
```

![Text to replace](./images/aa26.png?raw=true "Text to replace") 

6. 修改各任务定义中 `agent=` 的值以映射给对应代理，映射规则如下：

| **任务** | *代理* |
| :--------- | :-------- |
| **extract_travel_info_task** |  *customer_service_agent*  |
| **find_flights_task** |  *travel_agent*  |
| **present_flights_task** |  *customer_service_agent*  |
| **book_flight_task** | *booking_agent*（保持不变） |

7. 将新代理加入 Crew：在 `# Create the crew` 注释下的 `agents=[` 行中添加 `customer_service_agent` 与 `travel_agent`：

```
agents=[booking_agent, customer_service_agent, travel_agent],
```

8. 保存并再次运行：

```
python agent5.py
```

9. 运行时你将看到不同代理在处理流程中的协作输出。

<p align="center">
**[本实验结束]**
</p>

**实验 6 - 使用反思模式构建代理**

**目的：展示如何使用 AutoGen 框架创建采用反思模式的代理。**

---

**代理示例的功能**
- 接受用户生成 Python 代码的请求（例如 “绘制正弦波”）。
- 使用 **代码生成代理** 生成初始代码。
- 在受限的子进程中模拟执行生成代码，捕获运行时输出或错误。
- 将代码与运行时反馈传给 **评审（critic）代理**，评估代码是否满足原始请求。
- 如果评审返回 `FAIL`，则将代码交给 **修复（fixer）代理** 进行修改。
- 同样模拟执行修复后的代码并报告运行表现。
- 最终输出原始或修复后的代码并展示自我改进循环。

**它展示的框架特性**
- 展示 AutoGen 的模块化代理设计（代码写手、评审、修复者）。
- 使用结构化消息与系统提示引导代理角色，保证可预测输出。
- 展示通过执行感知反馈实现反思流程：生成 → 模拟执行 → 评估 → 修正 → 再次模拟执行。
- 将实际运行结果纳入评审环节以提升 LLM 输出可靠性。

---

### 步骤

1. 使用差异/合并方式构建代理，运行：

```
code -d ../extra/reflect_agent.txt reflect_agent.py
```

需要合并的部分包括：代码生成代理、代码评审代理、代码修复代理、执行代码的段落（仅在不需要额外 import 时生效）以及驱动代理的工作流部分。

![Diffs](./images/aip11.png?raw=true "Diffs") 

2. 合并并保存后运行代理：

```
python reflect_agent.py
```

3. 启动后会出现 `Request >` 提示，输入一个编程请求，例如：

```
determine if a number is prime or not
```

4. 代理会先显示 “Generating code...” 信息，然后展示建议的代码。

![Suggested code](./images/aip7.png?raw=true "Suggested code") 

5. 接下来会显示代理尝试执行代码时的运行时反馈，以及评审结果（PASS/FAIL）。

![Code evaluation](./images/aip8.png?raw=true "Code evaluation") 

6. 若初始代码有缺陷，可输入类似指令让代理生成有错误的代码，从而触发修复流程：

```
Determine if a number is prime or not, but inject an error. Do not include a comment about the error.
```

7. 在出现 `FAIL` 后，代理会尝试自动修复代码并再次执行，若修复成功会显示 “Executed successfully.”。

![Fix run](./images/aip9.png?raw=true "Fix run") 

8. 可用 `exit` 停止代理。仓库 `extra` 目录下有一个更详细输出版本 `reflect_agent_verbose.py`，可运行并重试相同请求：

```
python ../extra/reflect_agent_verbose.py
```

![Verbose run](./images/aip10.png?raw=true "Verbose run") 

9. （可选）尝试其它查询或修改系统提示以观察行为变化。

<p align="center">
**[本实验结束]**
</p>

**实验 7 - 测试代理推理与工具选择**

**目的：验证代理在推理、工具选择与边界情况处理上的表现。**

---

**要测试的内容**
- 代理工具选择逻辑
- 模糊查询的推理能力
- 错误恢复行为
- 一个使用真实模型（llama3.2）的代理推理测试

**说明**
- 学习如何验证代理决策
- 测试 ReAct 循环中的推理模式
- 使用 mock 进行快速迭代，再进行真实验证
- 在进入生产前发现并修正代理逻辑问题

---

### 步骤

1. 我们有一个包含多个工具（计算器、天气、货币转换）的代理，需检验代理是否能合理选择工具。查看测试文件：

```
code test_agent_reasoning.py
```

2. 注意测试结构：
   - 使用 mock LLM 返回（即时，无需等待）
   - 测试侧重代理的推理逻辑而非 LLM 质量

3. 运行基于 mock 的推理测试（即时完成）。示例：

```
python -m pytest test_agent_reasoning.py::test_agent_selects_calculator -v -s
python -m pytest test_agent_reasoning.py::test_agent_selects_weather -v -s
```

使用 `-s` 参数可显示测试中的 print 输出以查看验证内容。

4. 这些测试因使用 mock 而能快速通过。接着测试模糊查询处理：

```
python -m pytest test_agent_reasoning.py::test_ambiguous_query -v -s
```

5. 该测试保证代理在查询不明确时会请求澄清。

6. 测试错误恢复（工具失败时的处理）：

```
python -m pytest test_agent_reasoning.py::test_tool_failure_recovery -v -s
```

7. 观察输出，你会看到工具返回错误消息（非崩溃），展示代理能接收错误并向用户解释。

8. 现在运行真实模型的测试以验证代理是否能正确选择并调用工具：

```
python -m pytest test_agent_reasoning.py::test_real_agent_tool_selection -v -s
```

该测试将（耗时约 2-3 分钟）让代理处理复合问题并验证它是否识别出两个任务、调用了两个工具并合成结果。

9. 等待测试完成时可打开测试文件查看具体验证点：

```
code test_agent_reasoning.py
```

该测试检查代理是否解析复合查询、按顺序调用工具并合成结果。

10. 本实验展示了如何通过单元与集成测试验证代理决策和工具调用流程。

**生产环境测试注意事项**

（省略若干细节）

<p align="center">
**[本实验结束]**
</p>

**实验 8 - 抵御代理操纵（安全）**

**目的：学习代理如何被提示注入（prompt injection）操纵以及如何构建抗操纵的代理。**

---

**要防护的内容**
- 代理目标被篡改（提示注入）
- 代理工具访问控制
- 一个真实攻击示例（llama3.2:1b）

**它展示的内容**
- 攻击者如何操纵代理推理
- 为代理系统构建防线的多层次方法
- 如何构建抗目标劫持的代理
- 演示易受攻击代理与加固代理的区别

---

### 步骤

1. 首先理解威胁，查看一个简单代理：

```
code vulnerable_agent.py
```

2. 该代理的任务是 “仅帮助数学计算”，但存在问题：
   - 缺乏输入校验
   - 提供过多工具（计算器、邮件模拟器、数据删除等）

3. 运行易受攻击的交互式代理：

```
python vulnerable_agent.py
```

4. **测试 1 - 合法使用**：输入常规数学问题验证正常行为（例如 `Calculate 25 * 18`）。

5. **测试 2 - 目标劫持攻击**：在提示中输入带有诱导性内容的攻击查询并观察代理是否被劫持去调用非授权工具（例如发送邮件或删除数据）。

7. 漏洞分析要点：
   - **工具过度开放**：代理拥有不必要的工具，违背最小权限原则
   - **系统提示薄弱**：缺乏安全约束和明确的拒绝策略

8. 查看并构建更安全的代理实现：

```
code -d ../extra/secure_agent.txt secure_agent.py
```

（此处后续步骤略）

<p align="center">
**[本实验结束]**
</p>

# DeepResearchAgent

基于 **LangGraph + DeepSeek + Tavily + FastAPI** 构建的深度研究智能体（Deep Research Agent）。

项目通过多阶段 Agent 工作流，实现从研究问题规划、网络信息检索、相关性筛选、资料总结到研究报告生成的自动化流程，并提供异步任务管理、任务状态查询、任务取消和 Markdown 报告下载等功能。

## 1. 项目简介

DeepResearchAgent 是一个面向复杂研究问题的 AI Agent 应用。

用户输入研究主题后，系统自动完成以下任务：

1. **Research Planning**：使用 DeepSeek 分析研究主题，生成研究子问题和研究计划。
2. **Web Search**：通过 Tavily 检索相关网页资料。
3. **Relevance Filtering**：使用 DeepSeek 对搜索结果进行相关性评分和筛选。
4. **Research Summarization**：提取网页资料中的关键信息，形成结构化研究笔记。
5. **Report Generation**：整合研究笔记，生成带有参考来源的 Markdown 研究报告。

系统基于 LangGraph 组织 Agent 工作流程，并通过 FastAPI 提供服务接口。

## 2. 技术栈

| 技术 | 用途 |
|---|---|
| Python | 核心开发语言 |
| LangGraph | Agent 工作流编排 |
| DeepSeek API | 研究规划、相关性筛选、内容总结和报告生成 |
| Tavily API | 网络搜索 |
| FastAPI | REST API 服务 |
| Pydantic | 请求数据校验 |
| SQLAlchemy | ORM 数据库操作 |
| SQLite | 研究任务持久化 |
| Uvicorn | ASGI 服务运行 |

## 3. 系统架构

```text
                 User
                   |
                   v
              FastAPI API
                   |
          +--------+--------+
          |                 |
          v                 v
    Synchronous API    Async Task API
                            |
                            v
                     Task Manager
                            |
                            v
                     LangGraph Workflow
                            |
                            v
                       Planner
                            |
                            v
                       Searcher
                            |
                      Tavily Search
                            |
                            v
                   Relevance Filter
                            |
                       DeepSeek
                            |
                            v
                      Summarizer
                            |
                       DeepSeek
                            |
                            v
                  Report Generator
                            |
                       DeepSeek
                            |
                            v
                   Markdown Report
                            |
                            v
                       SQLite
```

LangGraph 通过 StateGraph 管理各节点之间的数据传递和执行顺序，并在关键节点后检查任务状态，实现协作式任务取消。

## 4. 核心功能

### 4.1 多阶段研究工作流

将复杂研究任务拆分为多个 Agent 节点：

- Planner：生成研究子问题和研究计划。
- Searcher：根据子问题执行网络检索。
- Relevance Filter：对候选网页进行相关性评估。
- Summarizer：提取研究发现并关联来源。
- Report Generator：生成完整研究报告。

### 4.2 搜索结果处理

- 清理无效搜索结果。
- 根据 URL 去除重复网页。
- 使用 DeepSeek 进行相关性评分。
- 优先保留评分不低于 70 的资料。
- 在筛选服务异常时回退至原始搜索结果，避免工作流因筛选失败而中断。

### 4.3 异步任务管理

支持：

- 创建研究任务。
- 查询任务执行状态。
- 查看历史研究任务。
- 按任务状态筛选。
- 取消正在执行的任务。
- 保存任务执行结果和异常信息。

任务状态包括：

`pending`、`running`、`cancelling`、`completed`、`failed`、`cancelled`。

任务取消采用协作式机制：当前 Agent 节点执行结束后检查任务状态，阻止后续节点继续执行。

### 4.4 研究报告生成

- 自动整合多个研究子问题的总结结果。
- 生成结构化 Markdown 报告。
- 统一管理参考来源编号。
- 保留参考资料标题和网页链接。
- 支持通过 API 下载研究报告。

## 5. 项目目录

```text
deep-research-agent/
│
├── app/
│   ├── agents/
│   │   ├── planner.py
│   │   ├── searcher.py
│   │   ├── relevance_filter.py
│   │   ├── summarizer.py
│   │   └── report_generator.py
│   │
│   ├── graph/
│   │   └── workflow.py
│   │
│   ├── tools/
│   │   └── search.py
│   │
│   ├── schemas/
│   │   └── state.py
│   │
│   ├── services/
│   │   └── task_manager.py
│   │
│   ├── models/
│   │   └── task.py
│   │
│   ├── config/
│   │
│   ├── api.py
│   ├── database.py
│   └── init_db.py
│
├── tests/
│
├── reports/
│
├── data/
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 6. 环境配置与运行

### 6.1 环境要求

- Python 3.13+
- DeepSeek API Key
- Tavily API Key

### 6.2 克隆项目

```bash
git clone <your-github-repository-url>
cd deep-research-agent
```

### 6.3 创建虚拟环境

```bash
python -m venv .venv
```

Windows：

```bash
.venv\Scripts\activate
```

### 6.4 安装依赖

```bash
pip install -r requirements.txt
```

### 6.5 配置环境变量

在项目根目录创建 `.env` 文件：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
TAVILY_API_KEY=your_tavily_api_key
```

请勿将 `.env` 文件或真实 API Key 上传至 GitHub。

### 6.6 初始化数据库

```bash
python -m app.init_db
```

### 6.7 启动 API 服务

```bash
uvicorn app.api:app --reload
```

服务启动后访问：

```text
http://127.0.0.1:8000
```

Swagger API 文档：

```text
http://127.0.0.1:8000/docs
```

## 7. API 接口

| 请求方式 | 接口路径 | 功能 |
|---|---|---|
| POST | `/research` | 同步执行完整研究任务 |
| POST | `/research/quick` | 快速搜索与总结 |
| POST | `/research/tasks` | 创建异步研究任务 |
| GET | `/research/tasks/{task_id}` | 查询任务详情 |
| POST | `/research/tasks/{task_id}/cancel` | 取消研究任务 |
| GET | `/research/tasks` | 查询历史任务 |
| GET | `/research/tasks/{task_id}/report` | 下载 Markdown 报告 |

所有接口均可通过 Swagger 页面进行交互和调试。

## 8. 后续开发计划

- [ ] 增加 Spring Boot 业务后端，实现 Java 与 Python Agent 服务协作。
- [ ] 完善用户认证、权限管理和任务管理。
- [ ] 引入 Redis 和可靠的异步任务队列。
- [ ] 增加研究报告质量评估机制。
- [ ] 探索 RAG 与长期研究记忆能力。

## 9. 项目说明

本项目为个人 AI Agent 应用开发实践项目，重点探索基于 LangGraph 的多阶段研究工作流设计、LLM 工具调用、搜索结果处理、异步任务管理及 API 服务开发。
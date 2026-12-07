# DeepResearchAgent

基于 **Java Spring Boot + Python + LangGraph + DeepSeek + Tavily** 构建的深度研究智能体（Deep Research Agent）。

项目采用 Java 与 Python 分层协作架构：Java Spring Boot 负责业务管理、研究任务持久化和 API 接入；Python LangGraph 负责多阶段 AI Agent 研究工作流，实现从研究规划、网络检索、相关性筛选、资料总结到研究报告生成的自动化流程。

系统支持异步研究任务、任务状态查询、取消任务、历史任务管理及 Markdown 报告下载。

## 1. 项目简介

DeepResearchAgent 是一个面向复杂研究问题的 AI Agent 应用。

用户提交研究主题后，系统自动完成以下流程：

1. **Research Planning**：使用 DeepSeek 分析研究主题，生成研究子问题和研究计划。
2. **Web Search**：通过 Tavily 检索相关网页资料。
3. **Relevance Filtering**：使用 DeepSeek 对搜索结果进行相关性评分和筛选。
4. **Research Summarization**：提取网页资料中的关键信息，形成结构化研究笔记。
5. **Report Generation**：整合研究笔记，生成带有参考来源的 Markdown 研究报告。

项目采用两个独立服务协作：

- **Java Backend**：基于 Spring Boot，负责研究任务管理、业务接口、数据库持久化和报告管理。
- **Python Agent**：基于 FastAPI 和 LangGraph，负责 AI 研究工作流及外部工具调用。

Java 后端通过 HTTP REST API 调用 Python Agent，实现完整研究任务的提交、状态跟踪、取消和报告获取。

## 2. 技术栈

| 技术 | 用途 |
|---|---|
| Java 25 | Java 后端开发 |
| Spring Boot 4 | 后端应用框架 |
| Spring Web MVC | REST API 服务 |
| Spring Data JPA | ORM 与数据库操作 |
| PostgreSQL 17 | Java 后端业务数据持久化 |
| Python 3.13 | AI Agent 开发 |
| LangGraph | Agent 工作流编排 |
| DeepSeek API | 研究规划、相关性筛选、内容总结和报告生成 |
| Tavily API | 网络搜索 |
| FastAPI | Python Agent API 服务 |
| Pydantic | 请求数据校验 |
| SQLAlchemy | Python 数据库操作 |
| SQLite | Python 研究任务持久化 |
| Uvicorn | Python ASGI 服务运行 |
| Maven | Java 项目构建与依赖管理 |

## 3. 系统架构

```text
                         User
                           |
                           v
                  Java Spring Boot
                       Backend
                           |
              +------------+------------+
              |                         |
              v                         v
       Research Controller       Task Controller
              |                         |
              +------------+------------+
                           |
                           v
                    Research Service
                           |
                           v
                    PostgreSQL
                           |
                           |
                    Python Agent Client
                           |
                     HTTP REST API
                           |
                           v
                    Python FastAPI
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

### 服务职责

**Java Backend（8080 端口）**

- 接收和管理研究任务。
- 提供统一的业务 REST API。
- 通过 HTTP 调用 Python Agent。
- 管理任务状态、执行次数及研究结果。
- 使用 PostgreSQL 持久化研究任务。
- 支持异步研究任务执行、取消、重试和报告下载。

**Python Agent（8000 端口）**

- 负责研究问题规划和子问题生成。
- 调用 Tavily 执行网页搜索。
- 使用 DeepSeek 进行相关性筛选和内容总结。
- 通过 LangGraph 管理多阶段研究工作流。
- 管理 Python 侧任务执行状态。
- 生成包含参考来源的 Markdown 研究报告。

## 4. 核心功能

### 4.1 多阶段研究工作流

通过 LangGraph 将复杂研究任务拆分为多个 Agent 节点：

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

Java 后端和 Python Agent 协同管理完整研究任务，支持：

- 创建研究任务。
- 后台执行完整研究流程。
- 查询任务执行状态。
- 查看历史研究任务。
- 取消正在执行的任务。
- 对失败任务进行重试。
- 保存任务执行结果和异常信息。

任务状态包括：

`PENDING`、`RUNNING`、`COMPLETED`、`FAILED`、`CANCELLED`。

Python Agent 内部还使用 `pending`、`running`、`cancelling`、`completed`、`failed`、`cancelled` 等状态管理工作流。

任务取消采用协作式机制：当前 Agent 工作流执行到检查点后响应取消状态，不强制中断正在执行的外部调用。

### 4.4 研究报告生成

- 自动整合多个研究子问题的总结结果。
- 生成结构化 Markdown 报告。
- 统一管理参考来源编号。
- 保留参考资料标题和网页链接。
- 支持通过 Java 后端接口下载完整研究报告。

### 4.5 Java 与 Python 服务通信

Java 后端通过 Spring `RestClient` 调用 Python FastAPI 服务，实现：

- 提交完整研究任务。
- 获取 Python 任务 ID。
- 定时查询 Python 任务状态。
- 获取研究任务执行结果。
- 下载 Markdown 研究报告。
- 向 Python Agent 发送取消请求。

## 5. 项目目录

```text
DeepResearchAgent/
│
├── app/                              # Python Agent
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
│   ├── api.py
│   ├── database.py
│   └── init_db.py
│
├── backend/                          # Java Spring Boot Backend
│   ├── src/
│   │   ├── main/
│   │   │   └── java/com/deepresearch/backend/
│   │   │       ├── BackendApplication.java
│   │   │       ├── AsyncConfig.java
│   │   │       ├── AsyncResearchExecutor.java
│   │   │       ├── PythonAgentClient.java
│   │   │       ├── ResearchController.java
│   │   │       ├── ResearchTaskController.java
│   │   │       ├── ResearchTaskService.java
│   │   │       ├── ResearchTaskRepository.java
│   │   │       ├── ResearchTask.java
│   │   │       ├── QuickResearchResponse.java
│   │   │       └── GlobalExceptionHandler.java
│   │   └── resources/
│   │
│   ├── pom.xml
│   └── README.md
│
├── tests/                            # Python 测试
├── reports/                          # Python 生成的报告
├── data/                             # Python SQLite 数据库
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 6. 环境配置与运行

项目由 Java 和 Python 两个独立服务组成，需要分别启动。

### 6.1 环境要求

- Python 3.13+
- JDK 25
- Maven 3.9+
- PostgreSQL 17
- DeepSeek API Key
- Tavily API Key

### 6.2 克隆项目

```bash
git clone https://github.com/awoainu/DeepResearchAgent.git
cd DeepResearchAgent
```

### 6.3 配置 Python Agent

创建虚拟环境：

```bash
python -m venv .venv
```

Windows 激活虚拟环境：

```bash
.venv\Scripts\activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

在项目根目录创建 `.env` 文件：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
TAVILY_API_KEY=your_tavily_api_key
```

初始化 Python 数据库：

```bash
python -m app.init_db
```

启动 Python Agent：

```bash
uvicorn app.api:app --reload --port 8000
```

Python API 文档：

```text
http://127.0.0.1:8000/docs
```

### 6.4 配置 Java Backend

首先确保 PostgreSQL 已安装并运行，然后创建数据库及对应用户。

Java 后端数据库连接配置位于：

```text
backend/src/main/resources/application.properties
```

配置示例：

```properties
spring.datasource.url=jdbc:postgresql://localhost:5432/deepresearch
spring.datasource.username=deepresearch_user
spring.datasource.password=your_database_password

spring.jpa.hibernate.ddl-auto=update
spring.jpa.show-sql=true
spring.jpa.properties.hibernate.format_sql=true
```

请根据自己的 PostgreSQL 配置修改数据库用户名和密码。该文件已加入 Git 忽略规则，不应上传包含真实密码的配置。

进入 Java 项目目录：

```bash
cd backend
```

使用 Maven 启动：

```bash
mvn spring-boot:run
```

也可以在 IntelliJ IDEA 中运行 `BackendApplication.java`。

Java 服务默认运行在：

```text
http://localhost:8080
```

### 6.5 启动顺序

建议按照以下顺序启动：

1. 启动 PostgreSQL 数据库。
2. 启动 Python Agent 服务（8000 端口）。
3. 启动 Java Backend 服务（8080 端口）。

两个服务都启动后，Java 后端即可通过 HTTP 调用 Python Agent。

## 7. API 接口

### 7.1 Python Agent API

| 请求方式 | 接口路径 | 功能 |
|---|---|---|
| POST | `/research` | 同步执行完整研究任务 |
| POST | `/research/quick` | 快速搜索与总结 |
| POST | `/research/tasks` | 创建异步研究任务 |
| GET | `/research/tasks` | 查询历史任务 |
| GET | `/research/tasks/{task_id}` | 查询任务详情 |
| POST | `/research/tasks/{task_id}/cancel` | 取消研究任务 |
| GET | `/research/tasks/{task_id}/report` | 下载 Markdown 报告 |

### 7.2 Java Backend API

统一接口前缀：`/api`

| 请求方式 | 接口路径 | 功能 |
|---|---|---|
| POST | `/api/research/quick` | 快速研究 |
| POST | `/api/tasks` | 创建研究任务 |
| GET | `/api/tasks` | 查询任务列表 |
| GET | `/api/tasks/{id}` | 查询任务详情 |
| POST | `/api/tasks/{id}/execute` | 执行快速研究任务 |
| POST | `/api/tasks/{id}/execute/full` | 提交完整异步研究任务 |
| POST | `/api/tasks/{id}/cancel` | 取消研究任务 |
| POST | `/api/tasks/{id}/retry` | 重试失败任务 |
| GET | `/api/tasks/{id}/report` | 下载 Markdown 研究报告 |

Java 服务可通过 `http://localhost:8080` 访问，Python 服务可通过 `http://127.0.0.1:8000/docs` 查看 Swagger API 文档。

## 8. 项目验证

项目已完成以下功能验证：

- Python 多阶段 LangGraph 研究工作流。
- 搜索结果去重与相关性筛选。
- Python 同步研究和快速研究 API。
- Python 异步任务创建、状态查询、取消和报告下载。
- Java Spring Boot 服务启动及 REST API。
- Java 与 PostgreSQL 数据库连接及任务持久化。
- Java 与 Python Agent 的 HTTP 通信。
- Java 提交完整异步研究任务并获取 Python 任务 ID。
- Java 后台跟踪研究任务状态。
- Java 获取并下载 Python 生成的 Markdown 研究报告。

完整研究任务已完成端到端联调验证。

## 9. 后续开发计划

- [ ] 增加用户认证与权限管理。
- [ ] 开发前端交互界面。
- [ ] 引入 Redis 和更可靠的异步任务队列。
- [ ] 增加研究报告质量评估机制。
- [ ] 探索 RAG 与长期研究记忆能力。
- [ ] 完善自动化测试与 Docker 部署。

## 10. 项目说明

本项目为个人 AI Agent 应用开发实践项目，重点探索：

- 基于 LangGraph 的多阶段研究工作流设计。
- LLM 工具调用与外部搜索服务集成。
- 搜索结果处理与研究报告自动生成。
- Java Spring Boot 与 Python AI 服务的分层协作。
- REST API 服务设计与跨语言服务通信。
- 异步任务管理及关系型数据库持久化。

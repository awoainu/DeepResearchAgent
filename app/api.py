from fastapi import (
    FastAPI,
    BackgroundTasks,
    HTTPException,
    Depends
)
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from app.database import get_db
from app.models.task import ResearchTask

from app.services.task_manager import (
    create_task,
    run_research_task,
    get_task,
    cancel_task,
    get_task_list
)


from fastapi.responses import Response
from pydantic import BaseModel
from app.graph.workflow import research_graph

# 创建 FastAPI 应用
app = FastAPI(
    title="DeepResearchAgent API",
    description="基于 LangGraph 的深度研究智能体",
    version="1.0.0"
)

# 定义用户输入的数据格式


class ResearchRequest(BaseModel):
    research_topic: str = Field(
        min_length=1,
        max_length=500
    )


# 定义研究接口
@app.post("/research")
def research(request: ResearchRequest):

    # 初始化 Agent 状态
    initial_state = {
        "research_topic": request.research_topic,
        "sub_questions": [],
        "research_plan": "",
        "search_results": [],
        "research_notes": [],
        "final_report": ""
    }

    # 执行研究工作流
    result = research_graph.invoke(initial_state)

    # 返回最终报告
    return {
        "research_topic": request.research_topic,
        "final_report": result["final_report"]
    }



from app.tools.search import search_web
from app.agents.summarizer import summarizer_node


@app.post("/research/quick")
def quick_research(request: ResearchRequest):

    # 只搜索两条网页
    results = search_web(
        request.research_topic,
        max_results=2
    )

    # 初始化轻量研究状态
    state = {
        "research_topic": request.research_topic,
        "sub_questions": [request.research_topic],
        "research_plan": "对用户提出的问题进行快速检索和总结。",
        "search_results": [
            {
                "query": request.research_topic,
                "results": results
            }
        ],
        "research_notes": [],
        "final_report": ""
    }

    # 调用总结节点
    summary_result = summarizer_node(state)

    return {
        "research_topic": request.research_topic,
        "search_results": results,
        "research_notes": summary_result["research_notes"]
    }


@app.post("/research/tasks")
def submit_research_task(
    request: ResearchRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    task_id = create_task(db, request.research_topic)

    background_tasks.add_task(run_research_task, task_id)

    return {
        "task_id": task_id,
        "status": "pending",
        "message": "研究任务已提交"
    }
   
   
@app.get("/research/tasks/{task_id}")
def get_research_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    task = get_task(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="研究任务不存在"
        )

    return task
    
    
@app.post("/research/tasks/{task_id}/cancel")
def cancel_research_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    result = cancel_task(db, task_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="研究任务不存在"
        )

    if result is False:
        raise HTTPException(
            status_code=409,
            detail="当前任务状态不允许取消"
        )

    task = db.get(ResearchTask, task_id)

    return {
        "task_id": task_id,
        "status": task.status,
        "message": "取消请求已提交"
    }
    
    
@app.get("/research/tasks")
def get_research_task_list(
    limit: int = 20,
    status: str | None = None,
    db: Session = Depends(get_db)
):
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="limit 必须在 1 到 100 之间"
        )

    allowed_statuses = [
        "pending",
        "running",
        "cancelling",
        "completed",
        "failed",
        "cancelled"
    ]

    if status is not None and status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="不支持的任务状态"
        )

    return get_task_list(db, limit, status)
    
    
    
@app.get("/research/tasks/{task_id}/report")
def download_research_report(
    task_id: str,
    db: Session = Depends(get_db)
):
    task = db.get(ResearchTask, task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="研究任务不存在"
        )

    if task.status != "completed" or not task.final_report:
        raise HTTPException(
            status_code=409,
            detail="研究报告尚未生成"
        )

    return Response(
        content=task.final_report,
        media_type="text/markdown",
        headers={
            "Content-Disposition":
                f'attachment; filename="research_report_{task_id}.md"'
        }
    )
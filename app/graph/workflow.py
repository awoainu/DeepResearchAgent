
from langgraph.graph import StateGraph, START, END

from app.schemas.state import ResearchState
from app.agents.planner import planner_node
from app.agents.searcher import searcher_node
from app.agents.summarizer import summarizer_node
from app.agents.report_generator import report_generator_node
from app.database import SessionLocal
from app.models.task import ResearchTask


def check_task_status(state: ResearchState):
    """检查研究任务是否收到取消请求"""

    if not state.get("task_id"):
        return "continue"

    db = SessionLocal()


    
        
def check_task_status(state: ResearchState):
    """检查研究任务是否收到取消请求"""
    if not state.get("task_id"):
        return "continue"
        
    db = SessionLocal()

    try:
        task = db.get(ResearchTask, state["task_id"])

        if task is None:
            return "cancel"

        if task.status in ["cancelling", "cancelled"]:
            return "cancel"

        return "continue"

    finally:
        db.close()

builder = StateGraph(ResearchState)

builder.add_node("planner", planner_node)
builder.add_node("searcher", searcher_node)
builder.add_node("summarizer", summarizer_node)
builder.add_node("report_generator", report_generator_node)

builder.add_edge(START, "planner")
builder.add_conditional_edges(
    "planner",
    check_task_status,
    {
        "continue": "searcher",
        "cancel": END
    }
)

builder.add_conditional_edges(
    "searcher",
    check_task_status,
    {
        "continue": "summarizer",
        "cancel": END
    }
)

builder.add_conditional_edges(
    "summarizer",
    check_task_status,
    {
        "continue": "report_generator",
        "cancel": END
    }
)
builder.add_edge("report_generator", END)

research_graph = builder.compile()


from langgraph.graph import StateGraph, START, END

from app.schemas.state import ResearchState
from app.agents.planner import planner_node
from app.agents.searcher import searcher_node
from app.agents.summarizer import summarizer_node


# 创建工作流
builder = StateGraph(ResearchState)

# 添加节点
builder.add_node("planner", planner_node)
builder.add_node("searcher", searcher_node)
builder.add_node("summarizer", summarizer_node)

# 设置执行顺序
builder.add_edge(START, "planner")
builder.add_edge("planner", "searcher")
builder.add_edge("searcher", "summarizer")
builder.add_edge("summarizer", END)

# 编译工作流
research_graph = builder.compile()

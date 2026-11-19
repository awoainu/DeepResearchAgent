
from langgraph.graph import StateGraph, START, END

from app.schemas.state import ResearchState
from app.agents.planner import planner_node


# 创建工作流
builder = StateGraph(ResearchState)

# 添加 Planner 节点
builder.add_node("planner", planner_node)

# 设置执行顺序
builder.add_edge(START, "planner")
builder.add_edge("planner", END)

# 编译工作流
research_graph = builder.compile()

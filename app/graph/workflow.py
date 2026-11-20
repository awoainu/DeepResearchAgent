
from langgraph.graph import StateGraph, START, END

from app.schemas.state import ResearchState
from app.agents.planner import planner_node
from app.agents.searcher import searcher_node
from app.agents.summarizer import summarizer_node
from app.agents.report_generator import report_generator_node


builder = StateGraph(ResearchState)

builder.add_node("planner", planner_node)
builder.add_node("searcher", searcher_node)
builder.add_node("summarizer", summarizer_node)
builder.add_node("report_generator", report_generator_node)

builder.add_edge(START, "planner")
builder.add_edge("planner", "searcher")
builder.add_edge("searcher", "summarizer")
builder.add_edge("summarizer", "report_generator")
builder.add_edge("report_generator", END)

research_graph = builder.compile()

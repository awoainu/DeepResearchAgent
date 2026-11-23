
from typing import TypedDict


class ResearchState(TypedDict):
    task_id: str
    
    # 用户输入的研究主题
    research_topic: str

    # AI 拆解出来的子研究问题
    sub_questions: list[str]

    # AI 制定的研究计划
    research_plan: str

    # 每个子问题对应的网页搜索结果
    search_results: list[dict]

    # AI 整理后的研究资料
    research_notes: list[dict]
    
    # AI 生成的最终研究报告
    final_report: str
    
    

from typing import TypedDict


class ResearchState(TypedDict):
    # 用户输入的研究主题
    research_topic: str

    # AI 拆解出来的子研究问题
    sub_questions: list[str]

    # AI 制定的研究计划
    research_plan: str

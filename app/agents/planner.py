
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from app.schemas.state import ResearchState


# 加载环境变量
load_dotenv()

# 创建 DeepSeek 客户端
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)


def planner_node(state: ResearchState) -> dict:
    """
    Research Planner Node:
    根据用户输入的研究主题，生成研究计划和子问题。
    """

    research_topic = state["research_topic"]

    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {
                "role": "system",
                "content": """
你是一名专业的学术研究规划助手。

你的任务是根据用户提供的研究主题，
拆解出具体、合理、具有研究价值的子问题，
并制定一份清晰的研究计划。

请严格按照 JSON 格式返回，格式如下：

{
    "sub_questions": [
        "子问题1",
        "子问题2",
        "子问题3"
    ],
    "research_plan": "具体的研究计划"
}

要求：
1. 生成 4 到 6 个子问题。
2. 子问题之间应具有逻辑关系。
3. 研究计划应包含清晰的研究步骤。
4. 只返回 JSON，不要添加其他解释。
"""
            },
            {
                "role": "user",
                "content": f"请为以下主题制定研究计划：{research_topic}"
            }
        ],
        response_format={"type": "json_object"},
        max_tokens=2000
    )

    # 获取模型返回的内容
    content = response.choices[0].message.content

    if not content or not content.strip():
        raise ValueError("模型没有返回有效内容")

    # 将 JSON 字符串转换为 Python 字典
    result = json.loads(content)

    # 检查模型返回的数据
    sub_questions = result["sub_questions"]
    research_plan = result["research_plan"]

    if not isinstance(sub_questions, list) or not sub_questions:
        raise ValueError("模型返回的子问题格式不正确")

    if not isinstance(research_plan, str):
        raise ValueError("模型返回的研究计划格式不正确")

    # 返回需要更新的 State 字段
    return {
        "sub_questions": sub_questions,
        "research_plan": research_plan
    }

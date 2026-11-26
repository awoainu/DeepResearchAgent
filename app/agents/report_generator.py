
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


def report_generator_node(state: ResearchState) -> dict:
    """
    根据研究计划和整理后的研究笔记生成完整研究报告。
    """

    research_notes = state.get("research_notes", [])
    print("\n========== 检查研究笔记来源 ==========")
    for note in research_notes:
        print("研究问题：", note.get("query"))
        print("来源数量：", len(note.get("sources", [])))
        for source in note.get("sources", []):
            print(
                source.get("source_id"),
                source.get("title"),
                source.get("url")
            )

    if not research_notes:
        raise ValueError("没有找到研究笔记，无法生成报告")

    # 整理研究资料，并为来源分配全局唯一编号
    report_data = []
    source_catalog = []

    for index, note in enumerate(research_notes, start=1):

        source_id_map = {}

        # 为当前研究问题的来源分配唯一编号
        for source in note.get("sources", []):
            old_id = source["source_id"]
            new_id = f"Q{index}-{old_id}"

            source_id_map[old_id] = new_id

            source_catalog.append({
                "source_id": new_id,
                "title": source.get("title", ""),
                "url": source.get("url", "")
            })

        # 整理重要发现及其来源编号
        key_points = []

        for point in note.get("key_points", []):
            key_points.append({
                "point": point.get("point", ""),
                "source_ids": [
                    source_id_map[source_id]
                    for source_id in point.get("source_ids", [])
                    if source_id in source_id_map
                ]
            })

        report_data.append({
            "query": note.get("query", ""),
            "summary": note.get("summary", ""),
            "key_points": key_points,
            "gaps": note.get("gaps", [])
        })

    # 构建提供给 DeepSeek 的研究资料
    context = {
        "research_topic": state["research_topic"],
        "research_plan": state["research_plan"],
        "research_notes": report_data,
        "available_sources": source_catalog
    }

    context_text = json.dumps(
        context,
        ensure_ascii=False,
        indent=2
    )

    print("\n========== 正在生成研究报告 ==========")

    
    # 将报告拆分为四个部分，分别生成
    sections = [
        {
            "title": "一、研究背景",
            "instruction": """
介绍研究主题的背景、研究意义和整体技术及产业发展情况。
说明本报告的研究范围，并自然引出后续分析。
"""
        },
        {
            "title": "二、研究内容与分析",
            "instruction": """
重点分析研究主题涉及的核心技术、技术路线和实际应用。
综合不同研究问题的资料，形成连贯的分析。
可以使用三级标题组织内容。
"""
        },
        {
            "title": "三、关键问题与未来发展趋势",
            "instruction": """
分析目前面临的主要技术、工程和产业挑战。
总结资料中明确提到的未来发展方向。
注意区分已有事实和预测，不要把预测写成已经实现的事实。
"""
        },
        {
            "title": "四、研究局限性与结论",
            "instruction": """
先说明现有研究资料的覆盖范围、证据不足和分析局限。
再总结本研究最重要的发现，回答研究主题提出的问题。
结论必须建立在已有资料基础上。
"""
        }
    ]

    generated_sections = []

    print("\n========== 开始分段生成研究报告 ==========")

    # 依次生成四个部分
    for section in sections:

        print(f"\n正在生成：{section['title']}")

        messages = [
            {
                "role": "system",
                "content": """
你是一名严谨的科研研究报告撰写助手。

请严格根据用户提供的研究资料撰写指定章节。

要求：
1. 只能使用提供的研究笔记，不得编造事实、数据和文献。
2. 重要事实和结论必须标注来源编号，例如 [Q1-S1]。
3. 只能使用资料中真实存在的来源编号。
4. 不要把缺乏证据的信息写成确定结论。
5. 不同来源观点不一致时，应谨慎说明。
6. 使用正式、连贯的中文学术表达。
7. 使用 Markdown 格式。
8. 只输出当前要求的章节，不要生成其他章节。
"""
            },
            {
                "role": "user",
                "content": f"""
研究主题：
{state["research_topic"]}

研究计划：
{state["research_plan"]}

研究资料：
{context_text}

当前需要生成的章节：
{section["title"]}

具体写作要求：
{section["instruction"]}

请生成这一章节的完整内容。
"""
            }
        ]

        response = client.chat.completions.create(
            model="deepseek-flash",
            messages=messages,
        )

        message = response.choices[0].message
        content = message.content

        print(
            f"{section['title']}生成结束原因：",
            response.choices[0].finish_reason
        )

        # 检查是否被截断
        if response.choices[0].finish_reason == "length":
            raise ValueError(
                f"{section['title']}生成被 Token 上限截断"
            )

        if not content or not content.strip():
            raise ValueError(
                f"{section['title']}生成失败，响应内容为空"
            )

        generated_sections.append(content.strip())

        print(f"{section['title']}生成完成！")

    # 合并四个部分
    report = f"# {state['research_topic']}\n\n"

    report += "\n\n".join(generated_sections)

    # 添加参考来源
    report += "\n\n## 五、参考来源\n"

    for source in source_catalog:
        report += (
            f"\n- [{source['source_id']}] "
            f"{source['title']}\n"
            f"  {source['url']}\n"
        )

    print("\n========== 研究报告生成完成 ==========")

    return {
        "final_report": report
    }

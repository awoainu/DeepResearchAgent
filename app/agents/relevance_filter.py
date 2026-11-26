
import os
import json

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)


def filter_relevant_results(
    query: str,
    results: list[dict],
    max_keep: int = 5
) -> list[dict]:
    """
    使用 DeepSeek 筛选与研究问题相关的网页资料。
    """

    if not results:
        return []

    # 整理候选资料
    candidates = []

    for index, item in enumerate(results):
        candidates.append({
            "index": index,
            "title": item.get("title", ""),
            "content": item.get("content", "")
        })

    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {
                "role": "system",
                "content": """
你是一名严谨的科研文献筛选助手。

请根据研究问题，判断每条网页资料是否具有实质相关性。

筛选标准：
1. 内容必须与研究问题直接相关。
2. 优先保留包含具体实验、理论分析、计算结果或技术机制的资料。
3. 仅仅出现相同关键词，但研究内容无关的资料应排除。
4. 不要仅因为网站类型或语言而排除资料。
5. 最多保留指定数量的资料。
6. 按相关性从高到低排列。

请返回合法 JSON，格式如下：

{
    "evaluations": [
        {
            "index": 0,
            "score": 95,
            "reason": "直接讨论研究问题涉及的物理机制",
            "selected": true
        },
        {
            "index": 1,
            "score": 20,
            "reason": "虽然关键词相似，但研究内容不相关",
            "selected": false
        }
    ]
}

评分标准：
90-100：高度相关，直接回答研究问题。
70-89：较高相关，包含有价值的相关信息。
50-69：部分相关，只能提供背景参考。
0-49：相关性较低，应排除。

最多选择 max_keep 条资料。
只选择评分不低于 70 的资料。
按照评分从高到低排列。
每条候选资料都必须给出评价。
"""
            },
            {
                "role": "user",
                "content": f"""
研究问题：
{query}

最多保留数量：
{max_keep}

候选网页资料：
{json.dumps(candidates, ensure_ascii=False, indent=2)}
"""
            }
        ],
        response_format={"type": "json_object"}
    )

    data = json.loads(response.choices[0].message.content)

    evaluations = data.get("evaluations", [])

    filtered_results = []
    
    print("\n========== 相关性筛选结果 ==========")
    
    # 按评分从高到低排序
    evaluations.sort(
        key=lambda item: item.get("score", 0),
        reverse=True
    )
    
    for item in evaluations:
        index = item.get("index")
        score = item.get("score", 0)
        reason = item.get("reason", "")
        selected = item.get("selected", False)
    
        print(f"\n候选资料编号：{index}")
        print(f"相关性评分：{score}")
        print(f"筛选理由：{reason}")
        print(f"是否保留：{'是' if selected else '否'}")
    
        if (
            selected
            and isinstance(index, int)
            and 0 <= index < len(results)
            and results[index] not in filtered_results
        ):
            filtered_results.append(results[index])
    
        if len(filtered_results) >= max_keep:
            break
    
    return filtered_results
    
    
if __name__ == "__main__":
    from app.tools.search import search_web

    query = "碱金属掺杂对铁电氧化物晶格结构和相稳定性的影响"

    print("\n开始 Tavily 搜索...")
    results = search_web(query, max_results=8)

    print(f"原始搜索结果：{len(results)} 条")

    print("\n开始 DeepSeek 相关性筛选...")
    filtered_results = filter_relevant_results(
        query=query,
        results=results,
        max_keep=5
    )

    print(f"\n筛选后结果：{len(filtered_results)} 条")

    for index, item in enumerate(filtered_results, start=1):
        print(f"\n========== 结果 {index} ==========")
        print("标题：", item.get("title"))
        print("网址：", item.get("url"))


from app.schemas.state import ResearchState
from app.tools.search import search_web
from app.agents.relevance_filter import filter_relevant_results


def searcher_node(state: ResearchState) -> dict:
    """
    根据 Planner 生成的子问题逐个搜索网页。
    """

    search_results = []
    seen_urls = set()

    # 遍历所有子研究问题
    for question in state["sub_questions"]:

        print(f"\n正在搜索：{question}")

        # 调用 Tavily 搜索工具
        results = search_web(question)
        # 去除不同研究问题之间重复的网页
        unique_results = []
        
        for item in results:
            url = item.get("url", "").strip().rstrip("/")
        
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(item)
        
        results = unique_results
        
        results = filter_relevant_results(
            query=question,
            results=results,
            max_keep=5
        )

        # 保存当前问题及其搜索结果
        search_results.append({
            "query": question,
            "results": results
        })

        print(f"找到 {len(results)} 条结果")

    # 返回需要更新的 State 字段
    return {
        "search_results": search_results
    }

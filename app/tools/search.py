
import os

from dotenv import load_dotenv
from tavily import TavilyClient


# 加载项目根目录下的 .env 文件
load_dotenv()

# 读取 Tavily API Key
api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    raise ValueError("没有找到 TAVILY_API_KEY，请检查 .env 文件")

# 创建 Tavily 客户端
tavily = TavilyClient(api_key=api_key)


def search_web(query: str) -> list[dict]:
    """
    使用 Tavily 搜索网页。

    Args:
        query: 搜索关键词或问题

    Returns:
        搜索结果列表
    """
    response = tavily.search(
        query=query,
        search_depth="basic",
        max_results=5
    )

    return response.get("results", [])


if __name__ == "__main__":
    results = search_web("人工智能在自动驾驶领域的最新应用")

    for index, item in enumerate(results, start=1):
        print(f"\n========== 搜索结果 {index} ==========")
        print("标题：", item.get("title"))
        print("网址：", item.get("url"))
        print("摘要：", item.get("content"))

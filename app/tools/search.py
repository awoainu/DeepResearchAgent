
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


def search_web(query: str, max_results: int = 8) -> list[dict]:
    response = tavily.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=False
    )

    results = response.get("results", [])

    filtered_results = []
    
    for item in results:
        title = item.get("title", "").strip()
        url = item.get("url", "").strip()
        content = item.get("content", "").strip()
    
        # 过滤标题、网址或正文为空的结果
        if not title or not url or not content:
            continue
    
        # 过滤标题直接等于网址的结果
        if title == url:
            continue
    
        filtered_results.append(item)
    
    return filtered_results


if __name__ == "__main__":
    results = search_web(
    "人工智能在自动驾驶领域的最新应用",
    max_results=2
)

    for index, item in enumerate(results, start=1):
        print(f"\n========== 搜索结果 {index} ==========")
        print("标题：", item.get("title"))
        print("网址：", item.get("url"))
        print("摘要：", item.get("content"))

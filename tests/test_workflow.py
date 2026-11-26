from pathlib import Path
from app.graph.workflow import research_graph


def main():
    # 初始化研究任务
    initial_state = {
        "research_topic": "人工智能在自动驾驶领域的应用及未来发展趋势"
    }

    # 调用 LangGraph 工作流
    result = research_graph.invoke(initial_state)
    
    # 检查不同研究问题之间是否存在重复 URL
    all_urls = []
    
    for group in result["search_results"]:
        for item in group["results"]:
            all_urls.append(item.get("url", "").strip().rstrip("/"))
    
    print("\n========== 搜索去重检查 ==========")
    print("搜索结果总数：", len(all_urls))
    print("不同 URL 数量：", len(set(all_urls)))
    print("重复 URL 数量：", len(all_urls) - len(set(all_urls)))
    
    # 获取最终研究报告
    final_report = result["final_report"]
    
    # 创建 reports 目录
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    
    # 保存 Markdown 报告
    report_path = report_dir / "research_report.md"
    report_path.write_text(final_report, encoding="utf-8")
    
    print(f"\n研究报告已保存至：{report_path.resolve()}")

    # 输出最终 State
    print("\n========== 最终研究状态 ==========")

    print("\n研究主题：")
    print(result["research_topic"])

    print("\n研究子问题：")
    for index, question in enumerate(result["sub_questions"], start=1):
        print(f"{index}. {question}")

    print("\n研究计划：")
    print(result["research_plan"])

    print("\n========== 整理后的研究资料 ==========")

    for note in result["research_notes"]:
        print("\n研究问题：", note["query"])

        print("\n整体总结：")
        print(note["summary"])

        print("\n重要发现：")
        for point in note["key_points"]:
            print("-", point["point"])
            print("  来源编号：", point["source_ids"])

        print("\n资料不足：")
        for gap in note["gaps"]:
            print("-", gap)

        print("\n参考来源：")
        for source in note["sources"]:
            print(source["source_id"], source["title"])
            print(source["url"])
            print("相关性评分：", source.get("relevance_score"))
            print("筛选理由：", source.get("relevance_reason"))
    print("\n========== 最终研究报告 ==========")
    print(result["final_report"])

if __name__ == "__main__":
    main()

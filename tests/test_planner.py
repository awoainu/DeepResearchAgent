
from app.agents.planner import planner_node


def main():
    # 模拟用户输入的研究主题
    state = {
        "research_topic": "人工智能在医疗影像诊断中的应用及发展趋势"
    }

    # 调用 Research Planner
    result = planner_node(state)

    # 打印研究子问题
    print("\n========== 研究子问题 ==========")

    for index, question in enumerate(result["sub_questions"], start=1):
        print(f"{index}. {question}")

    # 打印研究计划
    print("\n========== 研究计划 ==========")
    print(result["research_plan"])


if __name__ == "__main__":
    main()

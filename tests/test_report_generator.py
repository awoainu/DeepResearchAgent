
from app.agents.report_generator import report_generator_node


def main():
    # 使用已有的研究资料进行测试
    test_state = {
        "research_topic": "人工智能在自动驾驶领域的应用及未来发展趋势",
        "research_plan": "分析自动驾驶的核心技术、应用现状、面临的挑战及未来发展趋势。",
        "research_notes": [
            {
                "query": "自动驾驶的核心技术",
                "summary": "自动驾驶依赖环境感知、定位、决策规划和车辆控制等核心技术。",
                "key_points": [
                    {
                        "point": "激光雷达、摄像头和毫米波雷达是常见的环境感知传感器。",
                        "source_ids": ["S1"]
                    },
                    {
                        "point": "深度学习技术被广泛用于目标检测和场景理解。",
                        "source_ids": ["S2"]
                    }
                ],
                "gaps": [
                    "不同传感器方案在复杂天气下的性能对比资料不足。"
                ],
                "sources": [
                    {
                        "source_id": "S1",
                        "title": "自动驾驶环境感知技术研究",
                        "url": "https://example.com/source1"
                    },
                    {
                        "source_id": "S2",
                        "title": "深度学习在自动驾驶中的应用",
                        "url": "https://example.com/source2"
                    }
                ]
            }
        ]
    }

    result = report_generator_node(test_state)

    print("\n========== 最终研究报告 ==========\n")
    print(result["final_report"])


if __name__ == "__main__":
    main()

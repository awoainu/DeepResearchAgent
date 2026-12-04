
package com.deepresearch.backend;

import org.springframework.core.ParameterizedTypeReference;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.Map;

@Service
public class PythonAgentClient {

    private final RestClient restClient;

    public PythonAgentClient() {
        this.restClient = RestClient.builder()
                .baseUrl("http://127.0.0.1:8000")
                .build();
    }

    // 原有的快速研究接口
    public QuickResearchResponse quickResearch(String researchTopic) {
        return restClient.post()
                .uri("/research/quick")
                .body(Map.of("research_topic", researchTopic))
                .retrieve()
                .body(QuickResearchResponse.class);
    }

    // 提交完整研究任务
    public Map<String, Object> submitResearchTask(String researchTopic) {
        return restClient.post()
                .uri("/research/tasks")
                .body(Map.of("research_topic", researchTopic))
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});
    }

    // 查询 Python 任务状态
    public Map<String, Object> getResearchTask(String pythonTaskId) {
        return restClient.get()
                .uri("/research/tasks/{taskId}", pythonTaskId)
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});
    }

    // 下载完整 Markdown 研究报告
    public String downloadResearchReport(String pythonTaskId) {
        return restClient.get()
                .uri("/research/tasks/{taskId}/report", pythonTaskId)
                .retrieve()
                .body(String.class);
    }

    // 取消 Python 完整研究任务
    public Map<String, Object> cancelResearchTask(String pythonTaskId) {
        return restClient.post()
                .uri("/research/tasks/{taskId}/cancel", pythonTaskId)
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});
    }
}

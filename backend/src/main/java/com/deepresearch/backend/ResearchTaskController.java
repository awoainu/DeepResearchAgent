package com.deepresearch.backend;


import org.springframework.web.bind.annotation.*;

import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import java.nio.charset.StandardCharsets;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/tasks")
public class ResearchTaskController {

    private final ResearchTaskService taskService;

    public ResearchTaskController(ResearchTaskService taskService) {
        this.taskService = taskService;
    }

    // 创建研究任务
    @PostMapping
    public ResearchTask createTask(
            @RequestBody Map<String, String> request) {

        String researchTopic = request.get("research_topic");
        return taskService.createTask(researchTopic);
    }

    // 查询所有研究任务
    @GetMapping
    public List<ResearchTask> getAllTasks() {
        return taskService.getAllTasks();
    }

    // 根据 ID 查询研究任务
    @GetMapping("/{id}")
    public ResearchTask getTaskById(@PathVariable Long id) {
        return taskService.getTaskById(id);
    }

    // 异步提交研究任务
    @PostMapping("/{id}/execute")
    public Map<String, Object> executeTask(@PathVariable Long id) {

        ResearchTask task = taskService.executeResearch(id);

        return Map.of(
                "task_id", task.getId(),
                "status", task.getStatus(),
                "message", "研究任务已提交，正在后台执行"
        );
    }


    // 异步提交完整研究任务
    @PostMapping("/{id}/execute/full")
    public Map<String, Object> executeFullResearchTask(
            @PathVariable Long id) {

        ResearchTask task = taskService.executeFullResearch(id);

        return Map.of(
                "task_id", task.getId(),
                "status", task.getStatus(),
                "message", "完整研究任务已提交，正在后台执行"
        );
    }


    @PostMapping("/{id}/cancel")
    public ResearchTask cancelTask(@PathVariable Long id) {
        return taskService.cancelTask(id);
    }

    @PostMapping("/{id}/retry")
    public ResearchTask retryTask(@PathVariable Long id) {
        return taskService.retryTask(id);
    }

    // 下载完整研究报告
    @GetMapping("/{id}/report")
    public ResponseEntity<String> downloadReport(@PathVariable Long id) {
        ResearchTask task = taskService.getTaskById(id);

        if (!"COMPLETED".equals(task.getStatus())
                || task.getFinalReport() == null
                || task.getFinalReport().isBlank()) {
            throw new IllegalStateException("研究报告尚未生成");
        }

        return ResponseEntity.ok()
                .header(
                        HttpHeaders.CONTENT_DISPOSITION,
                        "attachment; filename=\"research_report_" + id + ".md\""
                )
                .contentType(new MediaType(
                        "text", "markdown", StandardCharsets.UTF_8))
                .body(task.getFinalReport());
    }
}

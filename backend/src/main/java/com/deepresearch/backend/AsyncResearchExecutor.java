
package com.deepresearch.backend;

import tools.jackson.databind.ObjectMapper;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;

import java.util.Map;

@Service
public class AsyncResearchExecutor {

    private final ResearchTaskRepository repository;
    private final PythonAgentClient pythonAgentClient;
    private final ObjectMapper objectMapper;

    public AsyncResearchExecutor(
            ResearchTaskRepository repository,
            PythonAgentClient pythonAgentClient,
            ObjectMapper objectMapper) {

        this.repository = repository;
        this.pythonAgentClient = pythonAgentClient;
        this.objectMapper = objectMapper;
    }

    // 原有：后台执行快速研究任务
    @Async
    public void execute(Long id) {
        try {
            ResearchTask task = getTask(id);

            if ("CANCELLED".equals(task.getStatus())) {
                return;
            }

            QuickResearchResponse response =
                    pythonAgentClient.quickResearch(task.getResearchTopic());

            task = getTask(id);

            if ("CANCELLED".equals(task.getStatus())) {
                return;
            }

            String result = objectMapper.writeValueAsString(response);
            task.setResearchResult(result);
            task.setStatus("COMPLETED");
            repository.save(task);

        } catch (Exception e) {
            ResearchTask task = getTask(id);

            if ("CANCELLED".equals(task.getStatus())) {
                return;
            }

            task.setStatus("FAILED");
            task.setResearchResult("研究执行失败：" + e.getMessage());
            repository.save(task);
        }
    }

    // 新增：后台执行完整研究任务
    @Async
    public void executeFullResearch(Long id) {
        try {
            ResearchTask task = getTask(id);

            if ("CANCELLED".equals(task.getStatus())) {
                return;
            }

            // 1. 向 Python 提交完整研究任务
            Map<String, Object> submitResult =
                    pythonAgentClient.submitResearchTask(
                            task.getResearchTopic());

            String pythonTaskId =
                    String.valueOf(submitResult.get("task_id"));

            if (pythonTaskId == null || "null".equals(pythonTaskId)) {
                throw new RuntimeException("Python 未返回任务 ID");
            }

            // 2. 保存 Python 返回的任务 ID
            task = getTask(id);
            task.setPythonTaskId(pythonTaskId);
            repository.save(task);

            // 3. 定期查询 Python 任务状态，最多等待 60 分钟
            long startTime = System.currentTimeMillis();
            long timeout = 60L * 60L * 1000L;

            while (System.currentTimeMillis() - startTime < timeout) {

                task = getTask(id);

                // Java 侧取消后，同时通知 Python
                if ("CANCELLED".equals(task.getStatus())) {
                    pythonAgentClient.cancelResearchTask(pythonTaskId);
                    return;
                }

                Map<String, Object> pythonTask =
                        pythonAgentClient.getResearchTask(pythonTaskId);

                String pythonStatus =
                        String.valueOf(pythonTask.get("status"));

                // 4. Python 研究完成，下载并保存报告
                if ("completed".equalsIgnoreCase(pythonStatus)) {

                    String report =
                            pythonAgentClient.downloadResearchReport(
                                    pythonTaskId);

                    task = getTask(id);

                    if ("CANCELLED".equals(task.getStatus())) {
                        return;
                    }

                    task.setFinalReport(report);
                    task.setStatus("COMPLETED");
                    repository.save(task);
                    return;
                }

                // 5. Python 研究失败
                if ("failed".equalsIgnoreCase(pythonStatus)) {

                    task = getTask(id);

                    if ("CANCELLED".equals(task.getStatus())) {
                        return;
                    }

                    task.setStatus("FAILED");
                    task.setResearchResult(
                            "完整研究执行失败：" + pythonTask.get("error"));
                    repository.save(task);
                    return;
                }

                // 6. Python 研究取消
                if ("cancelled".equalsIgnoreCase(pythonStatus)) {

                    task = getTask(id);
                    task.setStatus("CANCELLED");
                    repository.save(task);
                    return;
                }

                // pending、running、cancelling 状态继续等待
                Thread.sleep(2000);
            }

            // 7. 超时处理
            task = getTask(id);

            if (!"CANCELLED".equals(task.getStatus())) {
                task.setStatus("FAILED");
                task.setResearchResult("完整研究任务执行超时");
                repository.save(task);
            }

        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            markFailedUnlessCancelled(id, "研究任务等待被中断");

        } catch (Exception e) {
            markFailedUnlessCancelled(
                    id, "完整研究执行失败：" + e.getMessage());
        }
    }

    // 根据 Java 任务 ID 获取任务
    private ResearchTask getTask(Long id) {
        return repository.findById(id)
                .orElseThrow(() ->
                        new RuntimeException(
                                "Research task not found: " + id));
    }

    // 发生异常时更新失败状态，但不覆盖已取消状态
    private void markFailedUnlessCancelled(Long id, String message) {
        ResearchTask task = getTask(id);

        if ("CANCELLED".equals(task.getStatus())) {
            return;
        }

        task.setStatus("FAILED");
        task.setResearchResult(message);
        repository.save(task);
    }
}

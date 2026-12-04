
package com.deepresearch.backend;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
public class ResearchTaskService {

    private final ResearchTaskRepository repository;
    private final AsyncResearchExecutor asyncResearchExecutor;
    private final PythonAgentClient pythonAgentClient;

    public ResearchTaskService(
            ResearchTaskRepository repository,
            AsyncResearchExecutor asyncResearchExecutor,
            PythonAgentClient pythonAgentClient) {

        this.repository = repository;
        this.asyncResearchExecutor = asyncResearchExecutor;
        this.pythonAgentClient = pythonAgentClient;
    }

    // 创建研究任务
    @Transactional
    public ResearchTask createTask(String researchTopic) {
        ResearchTask task = new ResearchTask();
        task.setResearchTopic(researchTopic);
        task.setStatus("PENDING");

        return repository.save(task);
    }

    // 查询所有研究任务
    public List<ResearchTask> getAllTasks() {
        return repository.findAll();
    }

    // 根据 ID 查询研究任务
    public ResearchTask getTaskById(Long id) {
        return repository.findById(id)
                .orElseThrow(() ->
                        new RuntimeException("Research task not found: " + id));
    }

    // 更新任务状态和研究结果
    @Transactional
    public ResearchTask updateTask(
            Long id,
            String status,
            String researchResult) {

        ResearchTask task = getTaskById(id);
        task.setStatus(status);
        task.setResearchResult(researchResult);

        return repository.save(task);
    }

    // 异步提交研究任务
    public ResearchTask executeResearch(Long id) {
        ResearchTask task = getTaskById(id);

        if (!"PENDING".equals(task.getStatus())) {
            throw new IllegalStateException("只有待执行任务才能提交执行");
        }

        if (task.getAttemptCount() >= 3) {
            throw new IllegalStateException("任务执行次数已达到上限");
        }

        task.setAttemptCount(task.getAttemptCount() + 1);
        task.setStatus("RUNNING");

        repository.save(task);
        asyncResearchExecutor.execute(id);

        return task;
    }


    // 提交完整研究任务
    public ResearchTask executeFullResearch(Long id) {
        ResearchTask task = getTaskById(id);

        if (!"PENDING".equals(task.getStatus())) {
            throw new IllegalStateException("只有待执行任务才能提交执行");
        }

        if (task.getAttemptCount() >= 3) {
            throw new IllegalStateException("任务执行次数已达到上限");
        }

        task.setAttemptCount(task.getAttemptCount() + 1);
        task.setStatus("RUNNING");
        task.setPythonTaskId(null);
        task.setFinalReport(null);

        repository.save(task);

        asyncResearchExecutor.executeFullResearch(id);

        return task;
    }


    public ResearchTask cancelTask(Long id) {
        ResearchTask task = getTaskById(id);

        if ("COMPLETED".equals(task.getStatus())
                || "FAILED".equals(task.getStatus())
                || "CANCELLED".equals(task.getStatus())) {
            throw new IllegalStateException("任务已经结束，无法取消");
        }

        // 如果 Python 任务已经创建，通知 Python 取消
        if (task.getPythonTaskId() != null) {
            pythonAgentClient.cancelResearchTask(task.getPythonTaskId());
        }

        // 更新 Java 任务状态
        task.setStatus("CANCELLED");
        return repository.save(task);
    }

    public ResearchTask retryTask(Long id) {
        ResearchTask task = getTaskById(id);

        if (!"FAILED".equals(task.getStatus())) {
            throw new IllegalStateException("只有执行失败的任务才能重试");
        }

        if (task.getAttemptCount() >= 3) {
            throw new IllegalStateException("任务执行次数已达到上限，无法重试");
        }

        task.setStatus("PENDING");
        repository.save(task);

        return executeResearch(id);
    }
}

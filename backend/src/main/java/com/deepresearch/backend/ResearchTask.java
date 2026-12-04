
package com.deepresearch.backend;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "research_tasks")
public class ResearchTask {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 500)
    private String researchTopic;

    @Column(nullable = false, length = 50)
    private String status;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    @Column(columnDefinition = "TEXT")
    private String researchResult;

    // Python Agent 的任务 ID
    @Column(length = 36)
    private String pythonTaskId;

    // 完整 Markdown 研究报告
    @Column(columnDefinition = "TEXT")
    private String finalReport;

    @Column(nullable = false, columnDefinition = "integer default 0")
    private int attemptCount = 0;

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        updatedAt = LocalDateTime.now();
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = LocalDateTime.now();
    }

    public Long getId() {
        return id;
    }

    public String getResearchTopic() {
        return researchTopic;
    }

    public void setResearchTopic(String researchTopic) {
        this.researchTopic = researchTopic;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }

    public String getResearchResult() {
        return researchResult;
    }

    public void setResearchResult(String researchResult) {
        this.researchResult = researchResult;
    }

    public int getAttemptCount() {
        return attemptCount;
    }

    public void setAttemptCount(int attemptCount) {
        this.attemptCount = attemptCount;
    }

    public String getPythonTaskId() {
        return pythonTaskId;
    }

    public void setPythonTaskId(String pythonTaskId) {
        this.pythonTaskId = pythonTaskId;
    }

    public String getFinalReport() {
        return finalReport;
    }

    public void setFinalReport(String finalReport) {
        this.finalReport = finalReport;
    }
}


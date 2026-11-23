from datetime import datetime

from sqlalchemy import String, Text, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ResearchTask(Base):
    __tablename__ = "research_tasks"

    # 任务 ID，主键
    task_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    # 研究主题
    research_topic: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    # 任务状态：pending、running、completed、failed
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending"
    )

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.now
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.now,
        onupdate=datetime.now
    )
    # Planner 生成的子问题
    sub_questions: Mapped[list] = mapped_column(
        JSON,
        default=list
    )

    # Planner 生成的研究计划
    research_plan: Mapped[str] = mapped_column(
        Text,
        default=""
    )

    # 最终研究报告
    final_report: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # 错误信息
    error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
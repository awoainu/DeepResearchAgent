import uuid
from datetime import datetime, timezone

from app.database import SessionLocal
from app.models.task import ResearchTask
from app.graph.workflow import research_graph


def create_task(research_topic: str) -> str:
    """创建研究任务并保存到数据库"""

    task_id = str(uuid.uuid4())

    db = SessionLocal()

    try:
        task = ResearchTask(
            task_id=task_id,
            research_topic=research_topic,
            status="pending",
            created_at=datetime.now(timezone.utc),
            sub_questions=[],
            research_plan="",
            final_report=None,
            error=None
        )

        db.add(task)
        db.commit()

        return task_id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def run_research_task(task_id: str):
    """执行研究任务并更新数据库"""

    db = SessionLocal()

    try:
        task = db.get(ResearchTask, task_id)

        if task is None:
            return

        task.status = "running"
        db.commit()

        initial_state = {
            "research_topic": task.research_topic,
            "sub_questions": [],
            "research_plan": "",
            "search_results": [],
            "research_notes": [],
            "final_report": ""
        }

        result = research_graph.invoke(initial_state)

        task.sub_questions = result["sub_questions"]
        task.research_plan = result["research_plan"]
        task.final_report = result["final_report"]
        task.status = "completed"

        db.commit()

    except Exception as e:
        db.rollback()

        task = db.get(ResearchTask, task_id)

        if task is not None:
            task.status = "failed"
            task.error = str(e)
            db.commit()

    finally:
        db.close()


def get_task(task_id: str):
    """根据任务 ID 查询数据库中的任务"""

    db = SessionLocal()

    try:
        task = db.get(ResearchTask, task_id)

        if task is None:
            return None

        return {
            "task_id": task.task_id,
            "research_topic": task.research_topic,
            "status": task.status,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "sub_questions": task.sub_questions,
            "research_plan": task.research_plan,
            "final_report": task.final_report,
            "error": task.error
        }

    finally:
        db.close()
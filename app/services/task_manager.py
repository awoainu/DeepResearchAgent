import uuid
from datetime import datetime, timezone

from app.database import SessionLocal
from app.models.task import ResearchTask
from app.graph.workflow import research_graph


def create_task(db, research_topic: str) -> str:
    """创建研究任务并保存到数据库"""

    task_id = str(uuid.uuid4())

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

    try:
        db.add(task)
        db.commit()
        return task_id

    except Exception:
        db.rollback()
        raise


def run_research_task(task_id: str):
    """执行研究任务并更新数据库"""

    db = SessionLocal()

    try:
        task = db.get(ResearchTask, task_id)

        if task is None:
            return

        if task.status != "pending":
            return

        task.status = "running"
        task.updated_at = datetime.now(timezone.utc)
        db.commit()

        initial_state = {
            "task_id": task_id,
            "research_topic": task.research_topic,
            "sub_questions": [],
            "research_plan": "",
            "search_results": [],
            "research_notes": [],
            "final_report": ""
        }

        result = research_graph.invoke(initial_state)

        db.refresh(task)
        
        if task.status == "cancelling":
            task.status = "cancelled"
        else:
            task.sub_questions = result["sub_questions"]
            task.research_plan = result["research_plan"]
            task.final_report = result["final_report"]
            task.status = "completed"
            task.error = None
        
        task.updated_at = datetime.now(timezone.utc)
        db.commit()

    except Exception as e:
        db.rollback()

        try:
            task = db.get(ResearchTask, task_id)

            if task is not None:
                if task.status == "cancelling":
                    task.status = "cancelled"
                    task.error = None
                else:
                    task.status = "failed"
                    task.error = str(e)
                
                task.updated_at = datetime.now(timezone.utc)
                db.commit()

        except Exception:
            db.rollback()
            raise

    finally:
        db.close()


def get_task(db, task_id: str):
    """根据任务 ID 查询数据库中的任务"""

    task = db.get(ResearchTask, task_id)

    if task is None:
        return None

    return {
        "task_id": task.task_id,
        "research_topic": task.research_topic,
        "status": task.status,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
        "sub_questions": task.sub_questions,
        "research_plan": task.research_plan,
        "final_report": task.final_report,
        "error": task.error
    }
    

def cancel_task(db, task_id: str):
    """取消研究任务"""

    task = db.get(ResearchTask, task_id)

    if task is None:
        return None

    if task.status == "pending":
        task.status = "cancelled"

    elif task.status == "running":
        task.status = "cancelling"

    else:
        return False

    task.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return True
    
    
    
def get_task_list(
    db,
    limit: int = 20,
    status: str | None = None
):
    """查询研究任务列表"""

    tasks = db.query(ResearchTask)
    if status:
        tasks = tasks.filter(ResearchTask.status == status)
    tasks = (
        tasks
        .order_by(ResearchTask.created_at.desc())
        .limit(limit)
        .all()
    )
    

    return [
        {
            "task_id": task.task_id,
            "research_topic": task.research_topic,
            "status": task.status,
            "created_at": task.created_at.isoformat()
            if task.created_at else None,
            "updated_at": task.updated_at.isoformat()
            if task.updated_at else None
        }
        for task in tasks
    ]
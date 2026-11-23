from app.database import engine, Base
from app.models.task import ResearchTask

def init_db():
    Base.metadata.create_all(bind=engine)
    print("数据库和数据表创建成功！")

if __name__ == "__main__":
    init_db()
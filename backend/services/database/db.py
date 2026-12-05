from sqlalchemy import create_engine,event
from sqlalchemy.orm import sessionmaker ,declarative_base

DATABASE_URL = "sqlite:///./ai.db"

engine = create_engine(DATABASE_URL)

@event.listens_for(engine,"connect")
def enable_foreign_key(dbapi_connection,connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute('PRAGMA foreign_key = ON')
    cursor.close()

SessionLocal = sessionmaker(autocommit = False,autoflush=False,bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
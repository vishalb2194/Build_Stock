import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base
URL = os.getenv("DATABASE_URL", "sqlite:///./buildstock.db")
engine = create_engine(URL, connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {}, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
def init_db(): Base.metadata.create_all(bind=engine)
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

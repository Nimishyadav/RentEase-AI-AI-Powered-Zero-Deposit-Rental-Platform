"""SQLAlchemy database setup; SQLite by default, configurable via DATABASE_URL."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./rentease.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

def init_database():
    from . import models  # ensure model tables are registered
    from .services.seed import seed_database
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_database(db)

def get_db():
    # Keep API clients usable even when lifespan hooks are not driven by the server/test harness.
    init_database()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

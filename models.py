# models.py
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

# create parent class Base for models to inherit from
Base = declarative_base()

# Session model becomes the sessions table in SQLite
class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)
    tag = Column(String, nullable=True)

    # created_at is a timestamp; default is "now"
    ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    dates = Column(String, nullable=True)



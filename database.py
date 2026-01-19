# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# create local SqLite database
SQLALCHEMY_DATABASE_URL = 'sqlite:///sessions.db'

# create core engine connection between interface to the database
# check_same_thread=False is required for SQLite with FastAPI (multi-threaded requests)
engine = create_engine(SQLALCHEMY_DATABASE_URL,
                       connect_args={"check_same_thread": False})

# create session for API to talk to DB requests
# autocommit=False means you must commit manually
# autoflush=False means SQLAlchemy won’t auto-write pending changes mid-request
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


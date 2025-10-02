from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("Missing DATABASE_URL in .env")

# Engine
engine = create_engine(DATABASE_URL, echo=True)

# Base class
Base = declarative_base()

# Session factory
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


# Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

"""What it does:

SessionLocal is the SQLAlchemy session factory — it creates a new database session (a connection and context to talk with the DB).

The get_db() dependency:
Calls SessionLocal() to create a fresh DB session
Yields handles the session to the current API route handler so it can perform queries
After the request finishes, it closes the session.

🧠 Why it's used:
Session management is critical — every request should get its own DB session to avoid:
Connection leaks
Concurrency issues
The yield keyword allows FastAPI to do dependency injection"""    

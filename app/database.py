from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
from app.config import DATABASE_URL

# Base for model declarations
Base = declarative_base()

# Create engine with PostgreSQL connection URL from the environment
engine = create_engine(DATABASE_URL)  # No need for connect_args with PostgreSQL

# Scoped session to ensure thread-local session handling
SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))

# Dependency to yield a session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize the database (create all tables)
def init_db():
    Base.metadata.create_all(bind=engine)

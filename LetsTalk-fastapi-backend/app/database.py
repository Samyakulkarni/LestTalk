from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings


# Create the SQLAlchemy engine — connects FastAPI to your MySQL database
engine = create_engine(
    settings.DATABASE_URL,  # Example: mysql+pymysql://root:ROOT@localhost:3306/mydb
    pool_pre_ping=True      # Keeps connection alive and prevents stale connections
)

# Create a session factory for database operations
SessionLocal = sessionmaker(
    autocommit=False,  # Transactions must be committed manually
    autoflush=False,   # Prevents auto-flush until explicitly required
    bind=engine
)

# Base class for all models (used by SQLAlchemy ORM)
Base = declarative_base()


# Dependency for getting a database session inside routes/services
def get_db():
    """
    Creates a new SQLAlchemy session for each request
    and ensures it closes automatically after use.
    """
    db = SessionLocal()
    try:
        yield db  # This is provided as a dependency to FastAPI routes
    finally:
        db.close()

"""
Database configuration and connection management
"""
import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from app.models.models import Base

# Database connection string for SQL Server
def get_database_url():
    """Build the database connection URL"""
    db_server = os.getenv("DB_SERVER", "localhost")
    db_name = os.getenv("DB_NAME", "PST_Backup")
    db_user = os.getenv("DB_USER", "sa")
    db_password = os.getenv("DB_PASSWORD", "")
    
    # Using pyodbc driver for SQL Server
    connection_string = f"mssql+pyodbc://{db_user}:{db_password}@{db_server}/{db_name}?driver=ODBC+Driver+17+for+SQL+Server"
    return connection_string


# Create engine
engine = create_engine(
    get_database_url(),
    echo=False,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db() -> Session:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

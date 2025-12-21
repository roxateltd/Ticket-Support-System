from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_database_url():
    """Get database URL based on environment"""
    db_type = os.getenv("DATABASE_TYPE", "postgresql")

    if db_type == "sqlite":
        # SQLite for testing/development
        return "sqlite:///./test.db"
    elif db_type == "postgresql":
        # PostgreSQL for production
        DATABASE_HOST = os.getenv("DATABASE_HOST", "31.97.217.73")
        DATABASE_PORT = os.getenv("DATABASE_PORT", "5432")
        DATABASE_NAME = os.getenv("DATABASE_NAME", "hrtickets")
        DATABASE_USER = os.getenv("DATABASE_USER", "husain")
        DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "TT%%oo77")

        # URL encode the password to handle special characters
        encoded_password = quote_plus(DATABASE_PASSWORD)

        return f"postgresql://{DATABASE_USER}:{encoded_password}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"
    else:
        raise ValueError(f"Unsupported database type: {db_type}")

DATABASE_URL = get_database_url()

# Create engine with appropriate settings
if DATABASE_URL.startswith("sqlite"):
    # SQLite settings
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=os.getenv("DEBUG", "False").lower() == "true"
    )
else:
    # PostgreSQL settings
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        echo=os.getenv("DEBUG", "False").lower() == "true"
    )

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class
Base = declarative_base()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///smart_city.db")

# Create the SQLAlchemy engine
# Added check_same_thread=False for SQLite to avoid threading issues in Streamlit
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

# Create a sessionmaker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db_connection():
    """Returns a raw database connection (useful for pandas)."""
    return engine.connect()

def get_session():
    """Yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

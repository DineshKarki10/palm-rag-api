# Import the necessary libraries
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

# SQLAlchemy base class.
# All database models will inherit from this class.
class Base(DeclarativeBase):
    pass

# SQLite requires this argument when used with FastAPI,
# because requests can be handled across different threads.
connect_args = {}

if settings.database_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False

# Create the database engine.
engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    pool_pre_ping=True
)

# Create a reusable database session factory.
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False
)

def get_db() -> Generator[Session, None, None]:
    """
    Provides a database session to API endpoints.

    The session is automatically closed
    after the request finishes.
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

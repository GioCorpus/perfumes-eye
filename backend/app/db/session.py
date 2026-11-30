from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings


class Base(DeclarativeBase):
    pass


_engine = None
_SessionLocal = None


def get_engine(database_url: str | None = None):
    global _engine
    if _engine is None:
        url = database_url or settings.DATABASE_URL
        _engine = create_engine(
            url,
            poolclass=NullPool if settings.APP_ENV == "test" else None,
            pool_pre_ping=True,
            echo=settings.APP_DEBUG,
        )
    return _engine


def get_session_local(database_url: str | None = None):
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=get_engine(database_url)
        )
    return _SessionLocal


def get_db():
    db = get_session_local()()
    try:
        yield db
    finally:
        db.close()

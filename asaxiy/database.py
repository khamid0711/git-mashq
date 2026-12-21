# import os
# from sqlmodel import Session, create_engine
#
# def make_engine():
#     return create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
#
# def make_session(engine):
#     return Session(engine, expire_on_commit=False)
import os
from urllib.parse import quote_plus
from sqlalchemy.engine import Engine
from sqlmodel import SQLModel, create_engine

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def build_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url

    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "postgres")
    user = quote_plus(os.getenv("DB_USER", "postgres"))
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    return f"postgresql+psycopg://{user}:{password}@{host}:{port}/{name}"


def make_engine(database_url: str | None = None, echo: bool = False) -> Engine:
    url = database_url or build_database_url()
    return create_engine(url, echo=echo, pool_pre_ping=True)


def create_db_and_tables(engine: Engine) -> None:
    # Modellar metadata'ga ro'yxatdan o'tishi uchun import qilinadi
    from . import models  # noqa: F401

    SQLModel.metadata.create_all(engine)
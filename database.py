from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase

from settings import DATABASE_URL


class Base(DeclarativeBase):
    pass


engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
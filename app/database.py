from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import POOL_SIZE, database_url

engine = create_engine(
    database_url(), pool_size=POOL_SIZE, max_overflow=0, pool_timeout=8,
    pool_pre_ping=True, connect_args={"options": "-c timezone=UTC", "connect_timeout": 5},
)
Session = sessionmaker(engine, expire_on_commit=False)
ReadSession = sessionmaker(
    engine.execution_options(isolation_level="REPEATABLE READ"),
    expire_on_commit=False,
)


def ready():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1 FROM usuarios LIMIT 1"))

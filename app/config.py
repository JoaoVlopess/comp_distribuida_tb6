import os
from sqlalchemy import URL

PORTS = {"rest": 8001, "graphql": 8002, "soap": 8003, "grpc": 50051}
THREADS = int(os.getenv("SERVER_THREADS", "16"))
POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "16"))


def database_url():
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("POSTGRES_USER", "music"),
        password=os.getenv("POSTGRES_PASSWORD", "music_local"),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", os.getenv("POSTGRES_PORT", "55432"))),
        database=os.getenv("POSTGRES_DB", "music_tb6"),
    )

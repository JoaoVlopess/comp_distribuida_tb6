import logging

from anyio import to_thread
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config import THREADS
from app.database import ready

logger = logging.getLogger("music")


def build_app(title):
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def lifespan(app):
        to_thread.current_default_thread_limiter().total_tokens = THREADS
        yield

    app = FastAPI(title=title, lifespan=lifespan)

    @app.get("/health", include_in_schema=False)
    def health():
        ready()
        return {"status": "ok"}

    @app.exception_handler(Exception)
    async def unexpected(request, error):
        logger.error("Falha inesperada em %s", request.url.path, exc_info=error)
        return JSONResponse(
            status_code=500, content={"code": "INTERNAL", "message": "Erro interno"},
        )

    return app

import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from app.api import demo, health
from app.config import get_settings
from app.core.logging import configure_logging
from app.middleware.reqeuest_context import RequestContextMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    logger = logging.getLogger(__name__)
    logger.info(
        "app.startup",
        extra={"service": settings.service_name, "environment": settings.environment},
    )
    yield
    logger.info("app.shutdown")

def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(
        level=settings.log_level,
        service=settings.service_name,
        env=settings.environment,
    )

    app = FastAPI(
        title="AI System Observability Lab",
        version="0.0.0-m1",
        lifespan=lifespan,
    )

    app.include_router(health.router)
    app.include_router(demo.router)

    app.add_middleware(RequestContextMiddleware)
    return app

app = create_app()
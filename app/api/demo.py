"""
Demo endpoints -- something to observe.

WHY THIS FILE EXISTS
--------------------
At M1 the app's only telemetry is logs. But an app with no endpoints emits
no interesting logs. These toy endpoints exist purely to GENERATE signal:
normal successes, deliberate slowness, and deliberate errors -- the three
shapes you most want represented in logs when you later learn to query them.

Nothing here is business logic. It is a signal generator.

Note: log fields go through safe_extra(), which renames any field that would
collide with a reserved LogRecord attribute (like `name`). Without it,
`extra={"name": ...}` crashes the log call with a KeyError.
"""

import asyncio
import logging
import random

from fastapi import APIRouter, HTTPException

from app.core.logging import safe_extra

router = APIRouter(prefix="/demo", tags=["demo"])
logger = logging.getLogger(__name__)


@router.get("/hello")
async def hello(name: str = "world") -> dict[str, str]:
    """A plain success. Emits one info log with a structured field."""
    logger.info("demo.hello.called", extra=safe_extra(name=name))
    return {"message": f"hello, {name}"}


@router.get("/slow")
async def slow(max_ms: int = 800) -> dict[str, float]:
    """
    Sleeps a random amount up to max_ms. Useful for producing a spread of
    durations in the request.end log line, so latency looks realistic.
    """
    delay_s = random.uniform(0, max_ms / 1000)
    logger.info("demo.slow.sleeping", extra=safe_extra(planned_ms=round(delay_s * 1000, 2)))
    await asyncio.sleep(delay_s)
    return {"slept_ms": round(delay_s * 1000, 2)}


@router.get("/error")
async def error() -> dict[str, str]:
    """
    Fails ~50% of the time with a 500. Produces ERROR-level logs and non-200
    status codes -- the stuff you most want to be able to find later.
    """
    if random.random() < 0.5:
        logger.error("demo.error.boom", extra=safe_extra(reason="coin flip lost"))
        raise HTTPException(status_code=500, detail="deliberate demo failure")
    logger.info("demo.error.survived")
    return {"message": "survived this time"}
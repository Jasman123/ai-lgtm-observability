from __future__ import annotations

import logging
import sys
from datetime import datetime, timezone
import orjson


from app.core.context import get_correlation_id

_RESERVED = frozenset(
    {
        "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
        "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
        "created", "msecs", "relativeCreated", "thread", "threadName",
        "processName", "process", "taskName", "request_id", "trace_id",
        "message", "asctime",
    }
)


def safe_extra(**fields) -> dict:
    """
    Build a dict safe to pass as logging `extra=`.

    Any field whose name collides with a reserved LogRecord attribute (e.g.
    `name`, `module`, `process`) is renamed with a `ctx_` prefix. Without this,
    `logger.info(..., extra={"name": ...})` raises a KeyError inside logging.
    """
    out: dict = {}
    for key, value in fields.items():
        out[f"ctx_{key}" if key in _RESERVED else key] = value
    return out


class JsonFormatter(logging.Formatter):
    def __init__(self, *, service: str, env: str) -> None:
        super().__init__()
        self.service = service
        self.env = env

    def format(self, record: logging.LogRecord) -> str:
        dt = datetime.fromtimestamp(record.created, tz=timezone.utc)
        payload: dict = {
            "ts": dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{int(record.msecs):03d}Z",
            "level": record.levelname,
            "logger": record.name,
            "service": self.service,
            "env": self.env,
            "request_id": getattr(record, "request_id", None),
            "trace_id": getattr(record, "trace_id", None),
            "message": record.getMessage(),
        }

        for key, value in record.__dict__.items():
            if key not in _RESERVED and not key.startswith("_"):
                payload[key] = value
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return orjson.dumps(payload, default=str).decode()

class RequestContextFilter(logging.Filter):

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = get_correlation_id()
        record.trace_id = None

        return True
    
def configure_logging(*, level: str, service: str ="looplm-api", env: str = "development") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter(service=service, env=env))
    handler.addFilter(RequestContextFilter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))


    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logging.getLogger(name).handlers.clear()
        logging.getLogger(name).propagate = True
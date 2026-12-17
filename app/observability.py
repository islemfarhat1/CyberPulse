import json
import logging
import sys
import time
import uuid
from datetime import datetime, timezone

from fastapi import Request
from opentelemetry import trace

logger = logging.getLogger("cyberpulse")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)


def log_event(level, event, **fields):
    logger.log(level, json.dumps({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": logging.getLevelName(level),
        "service": "cyberpulse",
        "event": event,
        **fields,
    }))


async def request_logging(request: Request, call_next):
    request_id = uuid.uuid4().hex
    context = trace.get_current_span().get_span_context()

    trace_id = (
        format(context.trace_id, "032x")
        if context.is_valid else None
    )
    start = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        duration = (time.perf_counter() - start) * 1000

        if request.url.path not in ("/health", "/metrics"):
            level = (
                logging.ERROR if status_code >= 500
                else logging.WARNING if status_code >= 400
                else logging.INFO
            )

            log_event(
                level,
                "http_request",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status_code=status_code,
                duration_ms=round(duration, 3),
                trace_id=trace_id,
            )
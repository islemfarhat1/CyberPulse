import httpx
from fastapi import FastAPI, HTTPException, Query
from app.nvd import fetch_vulnerabilities
from app.rss import fetch_news
from app.kev import fetch_kev
from app.correlation import correlate
from prometheus_fastapi_instrumentator import Instrumentator
from app.observability import request_logging
from app.tracing import setup_tracing

app = FastAPI(title="CyberPulse", version="1.0.0")
app.middleware("http")(request_logging)

Instrumentator(
    excluded_handlers=["/metrics", "/health"]
).instrument(app).expose(app)
tracer_provider = setup_tracing(app)

def safe_fetch(function, *args):
    try:
        return function(*args)
    except httpx.HTTPError:
        raise HTTPException(502, "External source unavailable")


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/vulnerabilities")
def vulnerabilities(limit: int = Query(10, ge=1, le=50)):
    return safe_fetch(fetch_vulnerabilities, limit)


@app.get("/news")
def news(limit: int = Query(5, ge=1, le=20)):
    return safe_fetch(fetch_news, limit)


@app.get("/kev")
def kev(limit: int = Query(10, ge=1, le=50)):
    return list(safe_fetch(fetch_kev).values())[:limit]


@app.get("/threats")
def threats(limit: int = Query(20, ge=1, le=50)):
    return safe_fetch(correlate, limit)
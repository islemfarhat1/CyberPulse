import sys

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    ConsoleSpanExporter,
)
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor


def setup_tracing(app):
    provider = TracerProvider(
        resource=Resource.create({
            "service.name": "cyberpulse"
        })
    )

    provider.add_span_processor(
        SimpleSpanProcessor(
            ConsoleSpanExporter(out=sys.__stdout__)
        )
    )

    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=provider,
        excluded_urls="health,metrics",
    )

    HTTPXClientInstrumentor().instrument(
        tracer_provider=provider
    )

    return provider

import time
import uuid
import logging
import json

from prometheus_client import Counter, Histogram
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "route", "status"]
)

LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "route"]
)

logger = logging.getLogger("edxso.api")
logging.basicConfig(level=logging.INFO)


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.perf_counter()
        request_id = request.headers.get(
            "X-Request-ID", str(uuid.uuid4())
        )

        status = 500

        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            elapsed = time.perf_counter() - start

            route = request.scope.get("route")
            path = (
                getattr(route, "path", None)
                or "unmatched"
            )

            REQUESTS.labels(
                request.method, path, str(status)
            ).inc()

            LATENCY.labels(
                request.method, path
            ).observe(elapsed)

            logger.info(json.dumps({
                "event": "http_request",
                "request_id": request_id,
                "method": request.method,
                "route": path,
                "status": status,
                "duration_ms": round(elapsed * 1000, 2)
            }))


def metrics_endpoint():
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

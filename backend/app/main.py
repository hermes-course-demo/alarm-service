import time
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.access_log import configure_logging, log_event
from app.errors import error_response, register_error_handlers
from app.faults import error_spike_active
from app.routers import alarms, devices

configure_logging()

app = FastAPI(title="alarm-service", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)
register_error_handlers(app)
app.include_router(devices.router)
app.include_router(alarms.router)


@app.middleware("http")
async def access_log_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    started = time.perf_counter()
    error: str | None = None
    if request.url.path.startswith("/api") and error_spike_active():
        error = "upstream dependency unavailable"
        response: Response = error_response(500, "INTERNAL_ERROR", "Internal server error")
    else:
        try:
            response = await call_next(request)
        except Exception as exc:
            error = repr(exc)
            response = error_response(500, "INTERNAL_ERROR", "Internal server error")
    route = request.scope.get("route")
    log_event(
        "error" if response.status_code >= 500 else "info",
        method=request.method,
        path=request.url.path,
        route=getattr(route, "path", request.url.path),
        query=str(request.url.query),
        status=response.status_code,
        latency_ms=round((time.perf_counter() - started) * 1000, 1),
        **({"error": error} if error else {}),
    )
    return response


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}

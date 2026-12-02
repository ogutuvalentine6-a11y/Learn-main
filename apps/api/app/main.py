from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from app.core.config import get_settings

settings = get_settings()

app = FastAPI(title="Learn Platform API", version="0.1.0")

# ── Security headers (if the middleware module is still on disk) ──
try:
    from app.core.middleware import SecurityHeadersMiddleware
    app.add_middleware(SecurityHeadersMiddleware)
    print("[reconstruct] SecurityHeadersMiddleware attached")
except Exception as e:
    print(f"[reconstruct] SecurityHeadersMiddleware skipped: {e}")

# ── CORS ──
_origins = [
    origin.strip().rstrip("/")
    for origin in settings.CORS_ORIGINS.split(",")
    if origin.strip()
]

if not _origins:
    _origins = [settings.FRONTEND_URL.rstrip("/")]

if settings.ENV != "production":
    _origins.extend([
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ])

_origins = list(dict.fromkeys(_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Legacy-shape error handlers (frontend expects {error, fields}) ──
@app.exception_handler(HTTPException)
async def _http_exc(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": str(exc.detail), "fields": None},
    )

@app.exception_handler(RequestValidationError)
async def _validation_exc(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": "validation_error", "fields": jsonable_encoder(exc.errors())},
    )

# ── Routers (all present in app/routers/) ──
from app.routers import (  # noqa: E402
    academic, admin, admissions, analytics, assignments, attendance, auth,
    certificates, community, courses, finance, gamification, groups, guardian,
    homepage, institutions, jobs, learning, lesson_materials, live, media,
    messages, modules, notifications, payments, public_api, public, quizzes,
    reels, resources, search, study_notes, timetable, uploads, welfare, work_items,
)

for mod in (
    auth, courses, learning, payments, uploads, admin, public, media,
    homepage, resources, reels, live, community, analytics, public_api,
    assignments, certificates, notifications, admissions, modules, quizzes,
    guardian, jobs, gamification, finance, search, academic, timetable,
    attendance, welfare, work_items, institutions,
    study_notes, groups, messages, lesson_materials,
):
    try:
        app.include_router(mod.router)
    except Exception as e:
        print(f"[reconstruct] skipped {mod.__name__}: {e}")


@app.get("/health")
async def health():
    return {"status": "ok"}

# ── AI Study Assistant (added 2026-11-26) ──
from app.routers import study_assistant  # noqa: E402
app.include_router(study_assistant.router)

# The unauthenticated demo meeting WebSocket router is intentionally
# not registered. Authenticated Jitsi sessions use the live router.

# ── Background workers (added 2026-11-26) ──
# Self-disabling: any failure here is logged, never crashes the app.
try:
    import asyncio as _asyncio
    from app.workers.scheduler import Job, scheduler
    from app.workers.class_reminders import run as _class_reminders_run

    scheduler.register(Job(
        name="class_reminders",
        interval_seconds=60,
        fn=_class_reminders_run,
    ))

    @app.on_event("startup")
    async def _start_workers():
        scheduler.start()

    @app.on_event("shutdown")
    async def _stop_workers():
        await scheduler.stop()
except Exception as _e:  # noqa: BLE001
    print(f"[workers] disabled: {_e}")

# ── Admin credentials (added 2026-11-28) ──
from app.routers import admin_credentials  # noqa: E402
app.include_router(admin_credentials.router)

# ── Public AI assistant (added 2026-11-30) ──
from app.routers import public_ai  # noqa: E402
app.include_router(public_ai.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

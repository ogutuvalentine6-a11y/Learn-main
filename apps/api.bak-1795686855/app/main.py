from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database.session import init_db
from app.routers import (
    auth, conversations, groups, learning_progress, lesson_materials,
    lessons, live_classes, meetings, messages, notifications,
    study_assistant, study_notes, timetable, users, ws,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (
    auth.router, users.router, lessons.router, lesson_materials.router,
    live_classes.router, meetings.router, messages.router, conversations.router,
    groups.router, notifications.router, study_assistant.router,
    study_notes.router, timetable.router, learning_progress.router, ws.router,
):
    app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "app": settings.app_name}

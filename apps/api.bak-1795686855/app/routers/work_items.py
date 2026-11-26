from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.mongodb import get_database
from app.dependencies import get_current_user
from app.models.user import UserInDB
from app.models.work_items import NoteCreate, NoteInDB, TaskCreate, TaskUpdate, TaskInDB

router = APIRouter(prefix="/api/work", tags=["work-items"])


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _oid(value: str, field: str = "id") -> ObjectId:
    try:
        return ObjectId(value)
    except Exception:
        raise HTTPException(status_code=400, detail=f"Invalid {field}")


@router.post("/notes", response_model=NoteInDB, status_code=201)
async def create_note(payload: NoteCreate, auth: UserInDB = Depends(get_current_user)):
    now = _now()
    shared = []
    for value in payload.sharedWith:
        shared.append(str(_oid(value, "sharedWith")))
    doc = {
        "ownerId": ObjectId(auth.id),
        "title": payload.title,
        "content": payload.content,
        "visibility": payload.visibility,
        "institutionId": payload.institutionId,
        "sharedWith": shared,
        "createdAt": now,
        "updatedAt": now,
    }
    result = await get_database().notes.insert_one(doc)
    doc["_id"] = result.inserted_id
    return NoteInDB(**doc)


@router.get("/notes", response_model=list[NoteInDB])
async def list_notes(
    limit: int = Query(default=50, ge=1, le=100),
    auth: UserInDB = Depends(get_current_user),
):
    uid = str(auth.id)
    filt = {
        "$or": [
            {"ownerId": ObjectId(auth.id)},
            {"visibility": {"$in": ["shared", "class", "team"]}, "sharedWith": uid},
        ]
    }
    cursor = get_database().notes.find(filt).sort("updatedAt", -1).limit(limit)
    return [NoteInDB(**doc) async for doc in cursor]


@router.get("/notes/{note_id}", response_model=NoteInDB)
async def get_note(note_id: str, auth: UserInDB = Depends(get_current_user)):
    oid = _oid(note_id, "noteId")
    uid = str(auth.id)
    doc = await get_database().notes.find_one({
        "_id": oid,
        "$or": [{"ownerId": ObjectId(auth.id)}, {"sharedWith": uid}],
    })
    if not doc:
        raise HTTPException(status_code=404, detail="Note not found")
    return NoteInDB(**doc)


@router.delete("/notes/{note_id}")
async def delete_note(note_id: str, auth: UserInDB = Depends(get_current_user)):
    result = await get_database().notes.delete_one({
        "_id": _oid(note_id, "noteId"), "ownerId": ObjectId(auth.id),
    })
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"ok": True}


@router.post("/tasks", response_model=TaskInDB, status_code=201)
async def create_task(payload: TaskCreate, auth: UserInDB = Depends(get_current_user)):
    now = _now()
    assignee = _oid(payload.assigneeId, "assigneeId") if payload.assigneeId else None
    doc = {
        "ownerId": ObjectId(auth.id),
        "assigneeId": assignee,
        "title": payload.title,
        "description": payload.description,
        "status": payload.status,
        "priority": payload.priority,
        "dueAt": payload.dueAt,
        "createdAt": now,
        "updatedAt": now,
    }
    result = await get_database().tasks.insert_one(doc)
    doc["_id"] = result.inserted_id
    return TaskInDB(**doc)


@router.get("/tasks", response_model=list[TaskInDB])
async def list_tasks(
    status: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    auth: UserInDB = Depends(get_current_user),
):
    uid = ObjectId(auth.id)
    filt: dict = {"$or": [{"ownerId": uid}, {"assigneeId": uid}]}
    if status:
        filt["status"] = status
    cursor = get_database().tasks.find(filt).sort("dueAt", 1).limit(limit)
    return [TaskInDB(**doc) async for doc in cursor]


@router.patch("/tasks/{task_id}", response_model=TaskInDB)
async def update_task(task_id: str, payload: TaskUpdate, auth: UserInDB = Depends(get_current_user)):
    oid = _oid(task_id, "taskId")
    uid = ObjectId(auth.id)
    existing = await get_database().tasks.find_one({
        "_id": oid, "$or": [{"ownerId": uid}, {"assigneeId": uid}],
    })
    if not existing:
        raise HTTPException(status_code=404, detail="Task not found")

    updates = payload.model_dump(exclude_unset=True, exclude_none=True)
    if "assigneeId" in updates:
        updates["assigneeId"] = _oid(updates["assigneeId"], "assigneeId")
    updates["updatedAt"] = _now()
    updated = await get_database().tasks.find_one_and_update(
        {"_id": oid}, {"$set": updates}, return_document=True,
    )
    return TaskInDB(**updated)

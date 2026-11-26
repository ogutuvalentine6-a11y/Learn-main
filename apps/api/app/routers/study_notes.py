from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, field_validator

from app.db.mongodb import get_database
from app.dependencies import get_current_user, write_rate_guard
from app.models.user import UserInDB

router = APIRouter(
    prefix="/api/study-notes",
    tags=["study-notes"],
)


def _oid(value: str) -> ObjectId:
    try:
        return ObjectId(value)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid note id")


def _serialize(note: dict) -> dict:
    note["id"] = str(note.pop("_id"))
    note["userId"] = str(note["userId"])
    return note


class StudyNoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    content: str = Field(default="", max_length=20000)
    tags: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty")
        return value

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, values: list[str]) -> list[str]:
        cleaned = []
        for tag in values:
            tag = tag.strip()[:40]
            if tag and tag not in cleaned:
                cleaned.append(tag)
        return cleaned


class StudyNoteUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=180)
    content: str | None = Field(default=None, max_length=20000)
    tags: list[str] | None = Field(default=None, max_length=20)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty")
        return value

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return None
        cleaned = []
        for tag in values:
            tag = tag.strip()[:40]
            if tag and tag not in cleaned:
                cleaned.append(tag)
        return cleaned


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(write_rate_guard)],
)
async def create_note(
    payload: StudyNoteCreate,
    auth: UserInDB = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    doc = {
        "userId": ObjectId(auth.id),
        "title": payload.title,
        "content": payload.content,
        "tags": payload.tags,
        "createdAt": now,
        "updatedAt": now,
    }

    result = await get_database().study_notes.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize(doc)


@router.get("")
async def list_notes(
    limit: int = Query(default=50, ge=1, le=100),
    skip: int = Query(default=0, ge=0),
    tag: str | None = Query(default=None, max_length=40),
    auth: UserInDB = Depends(get_current_user),
):
    filt: dict = {"userId": ObjectId(auth.id)}
    if tag:
        filt["tags"] = tag.strip()

    cursor = (
        get_database()
        .study_notes.find(filt)
        .sort("updatedAt", -1)
        .skip(skip)
        .limit(limit)
    )

    notes = []
    async for note in cursor:
        notes.append(_serialize(note))

    return notes


@router.get("/{note_id}")
async def get_note(
    note_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    note = await get_database().study_notes.find_one({
        "_id": _oid(note_id),
        "userId": ObjectId(auth.id),
    })

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    return _serialize(note)


@router.patch(
    "/{note_id}",
    dependencies=[Depends(write_rate_guard)],
)
async def update_note(
    note_id: str,
    payload: StudyNoteUpdate,
    auth: UserInDB = Depends(get_current_user),
):
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No update fields provided")

    updates["updatedAt"] = datetime.now(timezone.utc)

    result = await get_database().study_notes.find_one_and_update(
        {
            "_id": _oid(note_id),
            "userId": ObjectId(auth.id),
        },
        {"$set": updates},
        return_document=True,
    )

    if not result:
        raise HTTPException(status_code=404, detail="Note not found")

    return _serialize(result)


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(write_rate_guard)],
)
async def delete_note(
    note_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    result = await get_database().study_notes.delete_one({
        "_id": _oid(note_id),
        "userId": ObjectId(auth.id),
    })

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")

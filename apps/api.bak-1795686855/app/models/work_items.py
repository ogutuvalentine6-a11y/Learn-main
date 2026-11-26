from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.models._types import PyObjectId

NoteVisibility = Literal["personal", "shared", "class", "team", "department", "institution"]
TaskStatus = Literal["pending", "in_progress", "completed", "cancelled"]
TaskPriority = Literal["low", "medium", "high", "critical"]


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(default="", max_length=20000)
    visibility: NoteVisibility = "personal"
    institutionId: str | None = None
    sharedWith: list[str] = Field(default_factory=list, max_length=100)


class NoteInDB(BaseModel):
    id: PyObjectId = Field(alias="_id", serialization_alias="id")
    ownerId: PyObjectId
    title: str
    content: str = ""
    visibility: NoteVisibility = "personal"
    institutionId: str | None = None
    sharedWith: list[str] = Field(default_factory=list)
    createdAt: datetime
    updatedAt: datetime

    model_config = {"populate_by_name": True}


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=10000)
    status: TaskStatus = "pending"
    priority: TaskPriority = "medium"
    dueAt: datetime | None = None
    assigneeId: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=10000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    dueAt: datetime | None = None
    assigneeId: str | None = None


class TaskInDB(BaseModel):
    id: PyObjectId = Field(alias="_id", serialization_alias="id")
    ownerId: PyObjectId
    assigneeId: PyObjectId | None = None
    title: str
    description: str = ""
    status: TaskStatus = "pending"
    priority: TaskPriority = "medium"
    dueAt: datetime | None = None
    createdAt: datetime
    updatedAt: datetime

    model_config = {"populate_by_name": True}

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.models._types import PyObjectId

InstitutionKind = Literal[
    "network", "authority", "group", "institution", "campus",
    "faculty", "department", "programme", "class", "learning_group",
]


class InstitutionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    kind: InstitutionKind = "institution"
    parentId: str | None = None
    countryCode: str | None = Field(default=None, min_length=2, max_length=2)


class InstitutionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    kind: InstitutionKind | None = None
    parentId: str | None = None
    countryCode: str | None = Field(default=None, min_length=2, max_length=2)
    status: Literal["active", "archived"] | None = None


class InstitutionInDB(BaseModel):
    id: PyObjectId = Field(alias="_id", serialization_alias="id")
    name: str
    kind: InstitutionKind
    parentId: str | None = None
    ancestorIds: list[str] = Field(default_factory=list)
    countryCode: str | None = None
    status: Literal["active", "archived"] = "active"
    createdAt: datetime
    updatedAt: datetime

    model_config = {"populate_by_name": True}


class MembershipCreate(BaseModel):
    userId: str
    institutionId: str
    role: Literal[
        "institution_admin", "campus_admin", "department_admin",
        "lecturer", "teacher", "staff", "student", "parent",
    ]


class MembershipInDB(BaseModel):
    id: PyObjectId = Field(alias="_id", serialization_alias="id")
    userId: PyObjectId
    institutionId: PyObjectId
    role: str
    status: Literal["active", "revoked"] = "active"
    createdAt: datetime
    updatedAt: datetime

    model_config = {"populate_by_name": True}

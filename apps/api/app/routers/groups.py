from datetime import datetime, timezone
import hashlib
import secrets

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, field_validator

from app.db.mongodb import get_database
from app.dependencies import get_current_user, write_rate_guard
from app.models.user import UserInDB

router = APIRouter(
    prefix="/api/groups",
    tags=["study-groups"],
)


def _now():
    return datetime.now(timezone.utc)


def _oid(value: str) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise HTTPException(status_code=400, detail="Invalid group id")
    return ObjectId(value)


def _user_oid(auth: UserInDB) -> ObjectId:
    if not ObjectId.is_valid(str(auth.id)):
        raise HTTPException(status_code=401, detail="Invalid user identity")
    return ObjectId(str(auth.id))


def _hash_invite(code: str) -> str:
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def _serialize(group: dict) -> dict:
    group["id"] = str(group.pop("_id"))
    group["ownerId"] = str(group["ownerId"])
    group["members"] = [str(member) for member in group.get("members", [])]
    group.pop("inviteHash", None)
    return group


async def _get_member_group(group_id: str, user_id: ObjectId) -> dict:
    group = await get_database().study_groups.find_one({
        "_id": _oid(group_id),
        "members": user_id,
    })
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


class GroupCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Group title cannot be empty")
        return value


class GroupUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Group title cannot be empty")
        return value


class GroupJoin(BaseModel):
    invite_code: str = Field(min_length=12, max_length=100)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(write_rate_guard)],
)
async def create_group(
    payload: GroupCreate,
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)
    invite_code = secrets.token_urlsafe(24)

    group = {
        "title": payload.title,
        "description": payload.description.strip(),
        "ownerId": user_id,
        "members": [user_id],
        "inviteHash": _hash_invite(invite_code),
        "createdAt": _now(),
        "updatedAt": _now(),
    }

    result = await get_database().study_groups.insert_one(group)
    group["_id"] = result.inserted_id

    response = _serialize(group)
    response["inviteCode"] = invite_code
    return response


@router.get("")
async def list_groups(
    limit: int = Query(default=50, ge=1, le=100),
    skip: int = Query(default=0, ge=0),
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)

    cursor = (
        get_database()
        .study_groups
        .find({"members": user_id})
        .sort("updatedAt", -1)
        .skip(skip)
        .limit(limit)
    )

    return [_serialize(group) async for group in cursor]


@router.get("/{group_id}")
async def get_group(
    group_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    group = await _get_member_group(group_id, _user_oid(auth))
    return _serialize(group)


@router.patch(
    "/{group_id}",
    dependencies=[Depends(write_rate_guard)],
)
async def update_group(
    group_id: str,
    payload: GroupUpdate,
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No changes provided")

    for key, value in updates.items():
        if isinstance(value, str):
            updates[key] = value.strip()

    updates["updatedAt"] = _now()

    result = await get_database().study_groups.find_one_and_update(
        {
            "_id": _oid(group_id),
            "ownerId": user_id,
        },
        {"$set": updates},
        return_document=True,
    )

    if not result:
        raise HTTPException(status_code=404, detail="Group not found")

    return _serialize(result)


@router.delete(
    "/{group_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(write_rate_guard)],
)
async def delete_group(
    group_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    result = await get_database().study_groups.delete_one({
        "_id": _oid(group_id),
        "ownerId": _user_oid(auth),
    })

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Group not found")


@router.post(
    "/join",
    dependencies=[Depends(write_rate_guard)],
)
async def join_group(
    payload: GroupJoin,
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)
    invite_hash = _hash_invite(payload.invite_code.strip())

    group = await get_database().study_groups.find_one_and_update(
        {"inviteHash": invite_hash},
        {
            "$addToSet": {"members": user_id},
            "$set": {"updatedAt": _now()},
        },
        return_document=True,
    )

    if not group:
        raise HTTPException(status_code=404, detail="Invalid invite code")

    return _serialize(group)


@router.post(
    "/{group_id}/leave",
    dependencies=[Depends(write_rate_guard)],
)
async def leave_group(
    group_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)
    group = await _get_member_group(group_id, user_id)

    if group["ownerId"] == user_id:
        raise HTTPException(
            status_code=400,
            detail="Group owner cannot leave; transfer ownership or delete the group",
        )

    await get_database().study_groups.update_one(
        {"_id": group["_id"]},
        {
            "$pull": {"members": user_id},
            "$set": {"updatedAt": _now()},
        },
    )

    return {"message": "You have left the group"}


@router.post(
    "/{group_id}/invite",
    dependencies=[Depends(write_rate_guard)],
)
async def renew_invite(
    group_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)
    invite_code = secrets.token_urlsafe(24)

    result = await get_database().study_groups.update_one(
        {
            "_id": _oid(group_id),
            "ownerId": user_id,
        },
        {
            "$set": {
                "inviteHash": _hash_invite(invite_code),
                "updatedAt": _now(),
            }
        },
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Group not found")

    return {"inviteCode": invite_code}

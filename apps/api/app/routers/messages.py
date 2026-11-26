from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, field_validator

from app.db.mongodb import get_database
from app.dependencies import get_current_user, write_rate_guard
from app.models.user import UserInDB


router = APIRouter(
    prefix="/api",
    tags=["conversations", "messages"],
)


def _now():
    return datetime.now(timezone.utc)


def _oid(value: str, label: str = "id") -> ObjectId:
    if not ObjectId.is_valid(value):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid {label}",
        )
    return ObjectId(value)


def _user_oid(auth: UserInDB) -> ObjectId:
    if not ObjectId.is_valid(str(auth.id)):
        raise HTTPException(
            status_code=401,
            detail="Invalid user identity",
        )
    return ObjectId(str(auth.id))


def _serialize(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))

    if "participants" in doc:
        doc["participants"] = [
            str(item) for item in doc["participants"]
        ]

    if "conversationId" in doc:
        doc["conversationId"] = str(doc["conversationId"])

    if "senderId" in doc:
        doc["senderId"] = str(doc["senderId"])

    if "readBy" in doc:
        doc["readBy"] = [str(item) for item in doc["readBy"]]

    return doc


async def _get_conversation(
    conversation_id: str,
    user_id: ObjectId,
) -> dict:
    conversation = await get_database().conversations.find_one({
        "_id": _oid(conversation_id, "conversation id"),
        "participants": user_id,
    })

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    return conversation


class ConversationCreate(BaseModel):
    participant_id: str = Field(
        min_length=24,
        max_length=24,
    )

    @field_validator("participant_id")
    @classmethod
    def validate_participant(cls, value: str) -> str:
        if not ObjectId.is_valid(value):
            raise ValueError("Invalid participant id")
        return value


class MessageCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=5000,
    )

    @field_validator("content")
    @classmethod
    def clean_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be empty")
        return value


@router.post(
    "/conversations",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(write_rate_guard)],
)
async def create_conversation(
    payload: ConversationCreate,
    auth: UserInDB = Depends(get_current_user),
):
    db = get_database()
    user_id = _user_oid(auth)
    other_id = _oid(payload.participant_id, "participant id")

    if user_id == other_id:
        raise HTTPException(
            status_code=400,
            detail="You cannot start a conversation with yourself",
        )

    other_user = await db.users.find_one({
        "_id": other_id,
        "status": {"$ne": "blocked"},
    })

    if not other_user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    participants = sorted(
        [user_id, other_id],
        key=str,
    )

    existing = await db.conversations.find_one({
        "participants": participants,
        "type": "direct",
    })

    if existing:
        return _serialize(existing)

    now = _now()

    conversation = {
        "type": "direct",
        "participants": participants,
        "createdAt": now,
        "updatedAt": now,
        "lastMessage": None,
    }

    result = await db.conversations.insert_one(conversation)
    conversation["_id"] = result.inserted_id

    return _serialize(conversation)


@router.get("/conversations")
async def list_conversations(
    limit: int = Query(default=30, ge=1, le=100),
    skip: int = Query(default=0, ge=0),
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)

    cursor = (
        get_database()
        .conversations
        .find({"participants": user_id})
        .sort("updatedAt", -1)
        .skip(skip)
        .limit(limit)
    )

    return [_serialize(item) async for item in cursor]


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    conversation = await _get_conversation(
        conversation_id,
        _user_oid(auth),
    )

    return _serialize(conversation)


@router.get("/conversations/{conversation_id}/messages")
async def list_messages(
    conversation_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    skip: int = Query(default=0, ge=0),
    auth: UserInDB = Depends(get_current_user),
):
    user_id = _user_oid(auth)

    conversation = await _get_conversation(
        conversation_id,
        user_id,
    )

    cursor = (
        get_database()
        .messages
        .find({"conversationId": conversation["_id"]})
        .sort("createdAt", -1)
        .skip(skip)
        .limit(limit)
    )

    messages = [_serialize(item) async for item in cursor]

    # Return oldest-to-newest within the requested page.
    messages.reverse()

    return messages


@router.post(
    "/conversations/{conversation_id}/messages",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(write_rate_guard)],
)
async def send_message(
    conversation_id: str,
    payload: MessageCreate,
    auth: UserInDB = Depends(get_current_user),
):
    db = get_database()
    user_id = _user_oid(auth)

    conversation = await _get_conversation(
        conversation_id,
        user_id,
    )

    now = _now()

    message = {
        "conversationId": conversation["_id"],
        "senderId": user_id,
        "content": payload.content,
        "readBy": [user_id],
        "createdAt": now,
        "updatedAt": now,
    }

    result = await db.messages.insert_one(message)
    message["_id"] = result.inserted_id

    await db.conversations.update_one(
        {
            "_id": conversation["_id"],
            "participants": user_id,
        },
        {
            "$set": {
                "lastMessage": {
                    "content": payload.content[:200],
                    "senderId": user_id,
                    "createdAt": now,
                },
                "updatedAt": now,
            }
        },
    )

    return _serialize(message)


@router.post(
    "/conversations/{conversation_id}/read",
    dependencies=[Depends(write_rate_guard)],
)
async def mark_conversation_read(
    conversation_id: str,
    auth: UserInDB = Depends(get_current_user),
):
    db = get_database()
    user_id = _user_oid(auth)

    conversation = await _get_conversation(
        conversation_id,
        user_id,
    )

    result = await db.messages.update_many(
        {
            "conversationId": conversation["_id"],
            "senderId": {"$ne": user_id},
            "readBy": {"$ne": user_id},
        },
        {
            "$addToSet": {"readBy": user_id},
        },
    )

    return {
        "markedRead": result.modified_count,
    }

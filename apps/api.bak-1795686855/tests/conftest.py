"""Pytest fixtures for the Learn API test suite.

Environment must be set BEFORE importing app.* so Settings picks up
the test database name. This avoids ever touching learn_db during tests.
"""
import os
import re
import uuid
from pymongo.uri_parser import parse_uri

# ── Isolated test database safety guard ──
# Tests clear collections only in a fresh, unique, local test database.
if os.environ.get("LEARN_ALLOW_ISOLATED_TEST_DB") != "1":
    raise RuntimeError(
        "Refusing to run tests: set LEARN_ALLOW_ISOLATED_TEST_DB=1 to "
        "authorize collection cleanup in a fresh, unique local test database."
    )

# ── Set test env FIRST — before any app imports ──
_test_database = os.environ.get(
    "LEARN_TEST_DATABASE",
    f"learn_test_{uuid.uuid4().hex}",
)
if not re.fullmatch(r"learn_test_[0-9a-f]{32}", _test_database):
    raise RuntimeError(
        "Refusing to run tests: LEARN_TEST_DATABASE must be "
        "learn_test_ followed by a fresh 32-character hexadecimal ID."
    )
os.environ["DATABASE_NAME"] = _test_database
os.environ.setdefault("MONGODB_URI", "mongodb://localhost:27017")

_test_uri = os.environ["MONGODB_URI"]

try:
    _parsed_uri = parse_uri(_test_uri)
except Exception as exc:
    raise RuntimeError(
        "Refusing to run tests: MONGODB_URI could not be safely parsed."
    ) from exc

_allowed_test_hosts = {"localhost", "127.0.0.1", "::1"}
_test_nodes = _parsed_uri.get("nodelist", [])

if not _test_nodes or any(
    host.strip("[]").lower() not in _allowed_test_hosts
    for host, _port in _test_nodes
):
    raise RuntimeError(
        "Refusing to run tests: destructive tests are permitted only "
        "against localhost, 127.0.0.1, or ::1."
    )

print(f"TEST DATABASE SAFETY: local MongoDB only; database={_test_database}")
os.environ["JWT_SECRET"] = "test-secret-" + "x" * 52
os.environ["PAYSTACK_SECRET_KEY"] = "sk_test_dummy"
os.environ["CLOUDINARY_CLOUD_NAME"] = "test_cloud"
os.environ["CLOUDINARY_API_KEY"] = "test_key"
os.environ["CLOUDINARY_API_SECRET"] = "test_secret"
os.environ["RESEND_API_KEY"] = "test_resend"
os.environ["REDIS_URL"] = ""

import pytest
from datetime import datetime, timezone

from httpx import ASGITransport, AsyncClient

from app.main import app
from app.db.mongodb import get_client, get_database
from app.core.security import hash_password
from app.services import rate_limiter


# ── One-off hash reuse (~250ms each otherwise) ──
_HASH = None


def _hash() -> str:
    global _HASH
    if _HASH is None:
        _HASH = hash_password("Passw0rd!")
    return _HASH


# ── Session: require a fresh isolated database and create indexes ──
# NOTE: this must be a *synchronous* fixture. pytest-asyncio's event_loop
# fixture is function-scoped by default; using `async def` at session scope
# raises ScopeMismatch. pymongo (sync) is already available via motor.
@pytest.fixture(scope="session", autouse=True)
def _init_indexes():
    from pymongo import MongoClient, ASCENDING
    from app.core.config import get_settings
    s = get_settings()

    # Independent safety barrier immediately before any collection cleanup.
    if s.DATABASE_NAME != _test_database or not re.fullmatch(
        r"learn_test_[0-9a-f]{32}", s.DATABASE_NAME
    ):
        raise RuntimeError(
            "Refusing test cleanup: database is not the generated isolated "
            "test database."
        )

    try:
        parsed = parse_uri(s.MONGODB_URI)
        nodes = parsed.get("nodelist", [])
    except Exception as exc:
        raise RuntimeError(
            "Refusing destructive tests: database URI validation failed."
        ) from exc

    allowed_hosts = {"localhost", "127.0.0.1", "::1"}

    if not nodes or any(
        host.strip("[]").lower() not in allowed_hosts
        for host, _port in nodes
    ):
        raise RuntimeError(
            "Refusing destructive tests: database connection is not local."
        )

    sync_client = MongoClient(s.MONGODB_URI, serverSelectionTimeoutMS=5000)
    try:
        sync_client.admin.command("ping")
        if _test_database in sync_client.list_database_names():
            raise RuntimeError(
                "Refusing test cleanup: the isolated test database already "
                "exists; choose a fresh LEARN_TEST_DATABASE value."
            )
    except RuntimeError:
        sync_client.close()
        raise
    except Exception as exc:
        sync_client.close()
        raise RuntimeError(
            "Refusing tests: local MongoDB could not be safely verified."
        ) from exc
    db = sync_client[s.DATABASE_NAME]

    db.users.create_index("email", unique=True)
    db.users.create_index("idNumber", unique=True)
    db.payments.create_index("reference", unique=True)
    db.enrollments.create_index(
        [("studentId", ASCENDING), ("courseId", ASCENDING)], unique=True
    )
    db.progresses.create_index(
        [("studentId", ASCENDING), ("sessionId", ASCENDING)], unique=True
    )
    db.sessions.create_index(
        [("courseId", ASCENDING), ("orderIndex", ASCENDING)], unique=True
    )
    db.reel_likes.create_index(
        [("reelId", ASCENDING), ("userId", ASCENDING)], unique=True
    )

    # Gamification unique constraints
    db.points_events.create_index(
        [("userId", 1), ("reason", 1), ("entityId", 1)], unique=True
    )
    db.user_badges.create_index(
        [("userId", 1), ("badgeId", 1)], unique=True
    )
    db.attendance.create_index(
        [("slotId", 1), ("date", 1), ("studentId", 1)], unique=True
    )
    yield

    sync_client.close()


# ── Per-test: reset Motor client, clear collections + rate limiter ──
@pytest.fixture(autouse=True)
async def _reset_state():
    # Motor binds its client to the event loop it was created on.
    # pytest-asyncio creates a fresh loop per test, so a cached client
    # from a prior test points at a dead loop -> "Event loop is closed".
    # Recreate the client for each test.
    from app.db import mongodb as _mongo
    if _mongo._client is not None:
        try:
            _mongo._client.close()
        except Exception:
            pass
        _mongo._client = None

    db = get_database()
    for coll in await db.list_collection_names():
        await db[coll].delete_many({})
    rate_limiter._mem.clear()
    yield


# ── HTTP client against ASGI app ──
@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c


@pytest.fixture
async def db():
    return get_database()


# ── User creation helper ──
async def _create_user(role: str, email: str) -> dict:
    db = get_database()
    now = datetime.now(timezone.utc)
    prefix = email.split("@")[0][:4].upper()
    doc = {
        "idNumber": f"ID-{prefix}",
        "fullName": f"Test {role.title()}",
        "email": email,
        "phone": "+254700000000",
        "location": "Nairobi",
        "school": "Test U",
        "fieldOfStudy": "CS",
        "courseOfStudy": "BSc",
        "password": _hash(),
        "role": role,
        "status": "active",
        "emailVerified": True,
        "createdAt": now,
        "updatedAt": now,
    }
    await db.users.insert_one(doc)
    # Return _id as string to match every API response shape (which
    # serializes ObjectId -> str). This makes fixtures interchangeable
    # with response.json()['_id'] values in tests.
    doc["_id"] = str(doc["_id"])
    return doc


@pytest.fixture
async def admin_user():
    return await _create_user("admin", "admin@example.com")


@pytest.fixture
async def staff_user():
    return await _create_user("staff", "staff@example.com")


@pytest.fixture
async def student_user():
    return await _create_user("student", "student@example.com")


async def _login(client: AsyncClient, email: str) -> None:
    r = await client.post(
        "/api/auth-login", json={"email": email, "password": "Passw0rd!"}
    )
    assert r.status_code == 200, r.text


# Each *_client fixture gets its OWN AsyncClient so cookie jars
# cannot leak between roles. (The previous design reused the shared
# `client` fixture and logged in each role sequentially — the last
# login won, so tests ran as the wrong role.)
def _new_client():
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.fixture
async def admin_client(admin_user):
    async with _new_client() as c:
        r = await c.post(
            "/api/auth-login",
            json={"email": "admin@example.com", "password": "Passw0rd!"},
        )
        assert r.status_code == 200, r.text
        yield c


@pytest.fixture
async def staff_client(staff_user):
    async with _new_client() as c:
        r = await c.post(
            "/api/auth-login",
            json={"email": "staff@example.com", "password": "Passw0rd!"},
        )
        assert r.status_code == 200, r.text
        yield c


@pytest.fixture
async def student_client(student_user):
    async with _new_client() as c:
        r = await c.post(
            "/api/auth-login",
            json={"email": "student@example.com", "password": "Passw0rd!"},
        )
        assert r.status_code == 200, r.text
        yield c


@pytest.fixture
async def sample_course(admin_client):
    r = await admin_client.post(
        "/api/course-create",
        json={
            "title": "Test Course",
            "description": "A test course for integration tests",
            "price": 1000,
        },
    )
    assert r.status_code == 201, r.text
    return r.json()

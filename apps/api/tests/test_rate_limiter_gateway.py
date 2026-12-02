import pytest
from fastapi import HTTPException

from app.services import rate_limiter


@pytest.mark.asyncio
async def test_production_without_redis_fails_closed(monkeypatch):
    monkeypatch.setattr(rate_limiter, "IS_PRODUCTION", True)
    monkeypatch.setattr(rate_limiter, "_redis", None)

    with pytest.raises(HTTPException) as error:
        await rate_limiter._check("test:production", 5, 60)

    assert error.value.status_code == 503


@pytest.mark.asyncio
async def test_production_redis_failure_fails_closed(monkeypatch):
    class BrokenRedis:
        async def eval(self, *args, **kwargs):
            raise ConnectionError("Simulated Redis outage")

    monkeypatch.setattr(rate_limiter, "IS_PRODUCTION", True)
    monkeypatch.setattr(rate_limiter, "_redis", BrokenRedis())

    with pytest.raises(HTTPException) as error:
        await rate_limiter._check("test:redis-failure", 5, 60)

    assert error.value.status_code == 503


def test_redis_sliding_window_is_atomic_script():
    script = rate_limiter._REDIS_WINDOW_SCRIPT

    for command in (
        "redis.call('TIME')",
        "redis.call('ZREMRANGEBYSCORE'",
        "redis.call('ZCARD'",
        "redis.call('ZADD'",
        "redis.call('PEXPIRE'",
    ):
        assert command in script

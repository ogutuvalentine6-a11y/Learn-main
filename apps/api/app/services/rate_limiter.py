"""Shared sliding-window rate limiting.

Redis is required in production so limits are shared across instances.
In-memory fallback is intentionally restricted to development/testing.
"""

import asyncio
import ipaddress
import logging
import secrets
import time
from collections import defaultdict, deque
from typing import Deque

from fastapi import HTTPException, Request

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

IS_PRODUCTION = settings.ENV.strip().lower() in {"production", "prod"}

_redis = None
if settings.REDIS_URL:
    try:
        import redis.asyncio as redis_async
        _redis = redis_async.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
        )
    except Exception:
        logger.exception("Unable to initialize Redis rate limiter")
        _redis = None


# Atomic sliding-window operation. Redis server time avoids clock skew
# between application instances. Each accepted request has a unique member.
_REDIS_WINDOW_SCRIPT = """
local t = redis.call('TIME')
local now = (tonumber(t[1]) * 1000) + math.floor(tonumber(t[2]) / 1000)
local window = tonumber(ARGV[1])
local cutoff = now - window

redis.call('ZREMRANGEBYSCORE', KEYS[1], '-inf', cutoff)

local count = redis.call('ZCARD', KEYS[1])
local limit = tonumber(ARGV[2])

if count >= limit then
    return 0
end

redis.call('ZADD', KEYS[1], now, ARGV[3])
redis.call('PEXPIRE', KEYS[1], window + 1000)
return 1
"""


async def _redis_sliding_window(key: str, limit: int, window_seconds: int) -> bool:
    if _redis is None:
        raise RuntimeError("Redis rate limiter is not configured")

    result = await _redis.eval(
        _REDIS_WINDOW_SCRIPT,
        1,
        key,
        window_seconds * 1000,
        limit,
        secrets.token_urlsafe(18),
    )
    return bool(result)


_mem: dict[str, Deque[float]] = defaultdict(deque)
_mem_lock = asyncio.Lock()


async def _mem_sliding_window(key: str, limit: int, window_seconds: int) -> bool:
    async with _mem_lock:
        now = time.monotonic()
        cutoff = now - window_seconds
        queue = _mem[key]

        while queue and queue[0] <= cutoff:
            queue.popleft()

        if len(queue) >= limit:
            return False

        queue.append(now)
        return True


async def _check(key: str, limit: int, window_seconds: int) -> bool:
    if _redis is not None:
        try:
            return await _redis_sliding_window(key, limit, window_seconds)
        except Exception:
            logger.exception("Redis rate-limit operation failed")
            if IS_PRODUCTION:
                raise HTTPException(
                    status_code=503,
                    detail="Rate-limiting service temporarily unavailable",
                )

    elif IS_PRODUCTION:
        raise HTTPException(
            status_code=503,
            detail="Rate-limiting service is not configured",
        )

    return await _mem_sliding_window(key, limit, window_seconds)


def _trusted_proxy_networks():
    networks = []
    for value in settings.TRUSTED_PROXY_IPS.split(","):
        value = value.strip()
        if not value:
            continue
        try:
            networks.append(ipaddress.ip_network(value, strict=False))
        except ValueError:
            logger.warning("Ignoring invalid TRUSTED_PROXY_IPS entry")
    return networks


def get_client_ip(request: Request) -> str:
    direct_ip = request.client.host if request.client else "unknown"

    try:
        peer = ipaddress.ip_address(direct_ip)
    except ValueError:
        return direct_ip

    trusted_networks = _trusted_proxy_networks()
    peer_is_trusted = any(
        peer.version == network.version and peer in network
        for network in trusted_networks
    )

    # Never trust forwarded headers from an untrusted direct peer.
    if not peer_is_trusted:
        return str(peer)

    forwarded = request.headers.get("x-forwarded-for", "")
    forwarded_hops = []

    for value in forwarded.split(","):
        try:
            forwarded_hops.append(ipaddress.ip_address(value.strip()))
        except ValueError:
            continue

    # Walk from the application-facing proxy toward the original client.
    chain = forwarded_hops + [peer]
    for hop in reversed(chain):
        is_trusted = any(
            hop.version == network.version and hop in network
            for network in trusted_networks
        )
        if not is_trusted:
            return str(hop)

    return str(peer)


async def general_limit(ip: str) -> bool:
    return await _check(f"rl:general:{ip}", 30, 60)


async def auth_limit(ip: str) -> bool:
    return await _check(f"rl:auth:{ip}", 5, 60)


async def upload_limit(ip: str) -> bool:
    return await _check(f"rl:upload:{ip}", 10, 60)


async def write_limit(ip: str) -> bool:
    return await _check(f"rl:write:{ip}", 20, 60)


async def enforce(kind: str, request: Request) -> bool:
    """Return True when the request is within its configured IP limit."""
    ip = get_client_ip(request)

    if kind == "auth":
        return await auth_limit(ip)
    if kind == "upload":
        return await upload_limit(ip)
    if kind == "write":
        return await write_limit(ip)

    return await general_limit(ip)

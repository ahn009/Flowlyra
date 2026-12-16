import asyncio
import weakref

from redis.asyncio import Redis

from app.config import get_settings

_clients: "weakref.WeakKeyDictionary[asyncio.AbstractEventLoop, Redis]" = weakref.WeakKeyDictionary()
_fallback: Redis | None = None


def get_redis() -> Redis:
    """Redis client bound to the running event loop.

    redis-py connection pools hold loop-bound transports; caching one
    client globally breaks when a process serves multiple loops (tests,
    embedded workers). Cache per running loop instead.
    """
    global _fallback
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        if _fallback is None:
            _fallback = Redis.from_url(get_settings().redis_url, decode_responses=True)
        return _fallback
    client = _clients.get(loop)
    if client is None:
        client = Redis.from_url(get_settings().redis_url, decode_responses=True)
        _clients[loop] = client
    return client


async def close_current_redis() -> None:
    """Close and evict the Redis client bound to the current event loop."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return
    client = _clients.pop(loop, None)
    if client is not None:
        await client.aclose()


def ns(*parts: str) -> str:
    """Compose a namespaced Redis key prefix using ``settings.redis_namespace``."""

    settings = get_settings()
    return ":".join([settings.redis_namespace, *parts])

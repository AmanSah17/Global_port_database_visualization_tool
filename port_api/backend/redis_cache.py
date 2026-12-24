import json
import os
from typing import Optional, Dict, Any
import redis
from logging_config import get_logger

logger = get_logger()

SESSION_TTL_SECONDS = 7 * 24 * 60 * 60  # 7 days (604,800 seconds)

_redis_client = None
_redis_mode = "uninitialized"


def get_redis_client():
    """Return a connected Redis client, falling back to fakeredis if no server is running."""
    global _redis_client, _redis_mode
    if _redis_client is not None:
        return _redis_client

    host = os.getenv("REDIS_HOST", "localhost")
    port = int(os.getenv("REDIS_PORT", "6379"))
    db = int(os.getenv("REDIS_DB", "0"))

    try:
        client = redis.Redis(
            host=host,
            port=port,
            db=db,
            decode_responses=True,
            socket_connect_timeout=2,
        )
        client.ping()
        _redis_client = client
        _redis_mode = "redis"
        logger.info(f"Connected to Redis server at {host}:{port}/{db}")
    except Exception as exc:
        import fakeredis

        _redis_client = fakeredis.FakeRedis(decode_responses=True)
        _redis_mode = "fakeredis"
        logger.warning(
            f"Redis server unavailable at {host}:{port} ({exc}); using in-process fakeredis fallback"
        )

    return _redis_client


def cache_user_session(
    token: str, user_data: Dict[str, Any], ttl_seconds: int = SESSION_TTL_SECONDS
) -> None:
    """Cache the authenticated user session and credentials metadata in Redis for 7 days."""
    client = get_redis_client()
    payload = json.dumps(user_data)
    client.setex(f"auth:session:{token}", ttl_seconds, payload)
    username = user_data.get("username")
    if username:
        client.setex(f"auth:user:{username}", ttl_seconds, payload)


def get_cached_session(token: str) -> Optional[Dict[str, Any]]:
    """Retrieve a cached user session by JWT token from Redis."""
    client = get_redis_client()
    raw = client.get(f"auth:session:{token}")
    if not raw:
        return None
    return json.loads(raw)


def get_session_ttl(token: str) -> int:
    """Return remaining TTL in seconds for a cached session."""
    client = get_redis_client()
    return int(client.ttl(f"auth:session:{token}"))


def invalidate_session(token: str) -> None:
    """Remove a cached session token from Redis on logout."""
    client = get_redis_client()
    client.delete(f"auth:session:{token}")


def get_cache_status() -> Dict[str, Any]:
    """Return Redis cache backend mode and configured TTL."""
    get_redis_client()
    return {
        "backend": _redis_mode,
        "ttl_seconds": SESSION_TTL_SECONDS,
        "ttl_days": 7,
    }

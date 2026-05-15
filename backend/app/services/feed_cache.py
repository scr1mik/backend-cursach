import json

from app.db.session import redis_client

FEED_CACHE_KEY = "feed:all"
FEED_CACHE_TTL_SECONDS = 60


async def get_cached_feed() -> list[dict] | None:
    raw = await redis_client.get(FEED_CACHE_KEY)
    if not raw:
        return None
    return json.loads(raw)


async def set_cached_feed(posts: list[dict]) -> None:
    await redis_client.set(FEED_CACHE_KEY, json.dumps(posts, default=str), ex=FEED_CACHE_TTL_SECONDS)


async def invalidate_feed_cache() -> None:
    await redis_client.delete(FEED_CACHE_KEY)

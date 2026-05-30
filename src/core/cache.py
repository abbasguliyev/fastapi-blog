import redis.asyncio as redis
from core.settings import settings
import json
from typing import Any

client = redis.from_url(settings.REDIS_URL)

async def get_cache(key: str) -> Any | None:
    data = await client.get(key)
    if data:
        return json.loads(data)
    return None

async def set_cache(key: str, value: Any, expire: int = 60) -> None:
    await client.set(key, json.dumps(value), ex=expire)

async def delete_cache(key: str) -> None:
    await client.delete(key)    

async def delete_cache_pattern(pattern: str) -> None:
    cursor = 0
    while True:
        cursor, keys = await client.scan(cursor, match=pattern, count=100)
        if keys:
            await client.delete(*keys)
        if cursor == 0:
            break
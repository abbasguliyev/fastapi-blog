from fastapi import Request
from fastapi.responses import JSONResponse
from core import cache
import asyncio

async def rate_limit_middleware(request: Request, call_next):
    ip = request.client.host
    key = f"rate_limit:{ip}"

    count = await cache.client.incr(key)
    if count == 1:
        await cache.client.expire(key, 60)
    
    if count > 100:
        return JSONResponse(
            status_code = 429,
            content = {"detail": "Too many request"}
        )
    
    return await call_next(request)

async def throttle_middlaware(request: Request, call_next):
    ip = request.client.host
    key = f"throttle:{ip}"

    count = await cache.client.incr(key)
    if count == 1:
        await cache.client.expire(key, 1)
    
    if count > 10:
        await asyncio.sleep(1)

    return await call_next(request)
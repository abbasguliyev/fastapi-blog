import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from starlette.middleware.base import BaseHTTPMiddleware

from core.database import engine
from core.middleware import rate_limit_middleware, throttle_middlaware

from user.router import router as user_router
from blog.router import router as blog_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()

os.makedirs("media/blogs", exist_ok=True)

app = FastAPI(lifespan=lifespan)

app.mount("/media", StaticFiles(directory="media"), name="media")
app.add_middleware(BaseHTTPMiddleware, dispatch=rate_limit_middleware)
app.add_middleware(BaseHTTPMiddleware, dispatch=throttle_middlaware)

app.include_router(user_router)
app.include_router(blog_router)

@app.get("/healthcheck")
async def healthcheck():
    return {"message": "OK"}
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import redis.asyncio as aioredis
from testcontainers.postgres import PostgresContainer
from testcontainers.redis import RedisContainer
from main import app
from core.database import Base, get_db
from core import cache
from unittest.mock import patch

@pytest.fixture(scope="session")
def redis_container():
    with RedisContainer() as r:
        yield r

@pytest.fixture(autouse=True)
async def override_redis(redis_container):
    url = f"redis://{redis_container.get_container_host_ip()}:{redis_container.get_exposed_port(6379)}"
    cache.client = aioredis.from_url(url)
    yield
    await cache.client.aclose()

@pytest.fixture(autouse=True)
def mock_celery():
    with patch("user.services.send_welcome_email.delay") as mock:
        yield mock

@pytest.fixture(scope="session")
def postgres():
    with PostgresContainer("postgres:17-alpine") as pg:
        yield pg

@pytest.fixture
async def db_session(postgres):
    url = postgres.get_connection_url().replace("psycopg2", "asyncpg")
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    session = async_sessionmaker(engine, expire_on_commit=False)
    async with session() as s:
        yield s

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()

@pytest.fixture
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
async def registered_user(client: AsyncClient):
    response = await client.post("/users/register", json={
        "first_name": "Jhon",
        "last_name": "Doe",
        "email": "test@example.com",
        "password": "password123"
    })
    return response

@pytest.fixture
async def auth_token(client: AsyncClient, registered_user):
    response = await client.post("/users/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    data = response.json()
    access_token = data["access_token"]
    return access_token
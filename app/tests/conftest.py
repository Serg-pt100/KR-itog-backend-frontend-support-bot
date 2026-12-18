import os
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.models import Base
from app.api.deps import get_session
from app.main import app
from app.tests.test_database import test_engine, TestSessionLocal


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    await test_engine.dispose()
    if os.path.exists("./test_chat.db"):
        os.remove("./test_chat.db")


@pytest_asyncio.fixture()
async def session():
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture()
async def client(session):
    async def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()

import asyncio

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
from backend.schemas import STaskStatusAddOrUpdate, STaskStatusPartialUpdate
from main import app
from backend.models import Base, TaskStatus, Task
from backend.database.db_sessions import db_backend_helper

# Тестовый движок (SQLite in-memory)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine_test = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
async_session_maker = async_sessionmaker(
    engine_test, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def prepare_database():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session():
    async with async_session_maker() as session:
        yield session


@pytest.fixture(autouse=True)
def override_dependencies(db_session):
    app.dependency_overrides[db_backend_helper.scoped_session_dependency] = lambda: db_session  # type: ignore
    app.dependency_overrides[db_backend_helper.session_dependency] = lambda: db_session  # type: ignore
    yield
    app.dependency_overrides.clear()  # type: ignore


@pytest_asyncio.fixture(scope="session")
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test/api") as ac:
        yield ac


@pytest_asyncio.fixture(autouse=True, scope="function")
async def prepare_database():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture(autouse=True)
async def setup_status_and_task(db_session):
    await db_session.execute(text("DELETE FROM tasks"))
    await db_session.execute(text("DELETE FROM task_statuses"))
    await db_session.commit()
    status = TaskStatus(label="created")
    db_session.add(status)
    await db_session.commit()
    await db_session.refresh(status)
    task = Task(title="Test task", description="Some description", status_id=status.id)
    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    return {
        "status": status,
        "task": task,
        "add_schema": STaskStatusAddOrUpdate(label="created"),
        "update_schema": STaskStatusPartialUpdate(label="done"),
    }

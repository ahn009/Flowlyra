import json
import os
from datetime import timedelta

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.dialects.postgresql import ARRAY, INET, JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.ext.compiler import compiles

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test.db")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("BCRYPT_ROUNDS", "4")  # speed only; production default is 12


def _start_test_redis_if_needed():
    """Tests expect Redis at REDIS_URL. If none is reachable (typical for a
    fresh clone / CI without services), serve an in-process fake Redis on
    the same address so the suite is self-contained. A real Redis, when
    present, is always preferred."""
    import socket
    import threading
    from urllib.parse import urlparse

    parsed = urlparse(os.environ["REDIS_URL"])
    host = parsed.hostname or "localhost"
    port = parsed.port or 6379
    try:
        with socket.create_connection((host, port), timeout=0.5) as sock:
            sock.sendall(b"PING\r\n")
            if b"PONG" in sock.recv(64):
                return None  # real Redis is up
    except OSError:
        pass
    if host == "localhost":
        host = "127.0.0.1"
    try:
        from fakeredis import TcpFakeServer
    except ImportError:
        return None  # let tests fail with the real connection error

    class _ReusableFakeRedis(TcpFakeServer):
        allow_reuse_address = True
        daemon_threads = True
        block_on_close = False

    try:
        server = _ReusableFakeRedis((host, port))
    except OSError:
        return None  # something is already listening; assume it is Redis
    thread = threading.Thread(target=server.serve_forever, name="flowlyra-test-redis", daemon=True)
    thread.start()
    return server, thread


@pytest.fixture(scope="session", autouse=True)
def test_redis_server():
    """Own and shut down the fake Redis listener for the full test session."""
    started = _start_test_redis_if_needed()
    try:
        yield
    finally:
        if started is not None:
            server, thread = started
            server.shutdown()
            server.server_close()
            thread.join()


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(type_, compiler, **kw):
    return "JSON"


@compiles(ARRAY, "sqlite")
def _compile_array_sqlite(type_, compiler, **kw):
    return "JSON"


def _array_bind_processor(self, dialect):
    if dialect.name != "sqlite":
        return None

    def process(value):
        if isinstance(value, (list, tuple)):
            return json.dumps(list(value))
        return value

    return process


def _array_result_processor(self, dialect, coltype):
    if dialect.name != "sqlite":
        return None

    def process(value):
        if value is None or isinstance(value, list):
            return value
        try:
            return json.loads(value)
        except Exception:  # noqa: BLE001
            return []

    return process


ARRAY.bind_processor = _array_bind_processor
ARRAY.result_processor = _array_result_processor


@compiles(PG_UUID, "sqlite")
def _compile_uuid_sqlite(type_, compiler, **kw):
    return "CHAR(36)"


@compiles(INET, "sqlite")
def _compile_inet_sqlite(type_, compiler, **kw):
    return "TEXT"


from app.db.session import Base, get_db
from app.main import fastapi_app
from app.middleware.auth import create_token, hash_password
from app.models.organization import Organization
from app.models.user import User

TEST_DB_URL = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(TEST_DB_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_schema():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    try:
        yield
    finally:
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)
        finally:
            await engine.dispose()


@pytest_asyncio.fixture(autouse=True)
async def clean_db(setup_schema):
    from app.db.redis import close_current_redis

    async with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(table.delete())
    try:
        yield
    finally:
        try:
            async with engine.begin() as conn:
                for table in reversed(Base.metadata.sorted_tables):
                    await conn.execute(table.delete())
        finally:
            await close_current_redis()


@pytest_asyncio.fixture
async def db():
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def org(db: AsyncSession):
    org = Organization(name="Test Org", slug="test-org", plan="business", seats=10)
    db.add(org)
    await db.commit()
    await db.refresh(org)
    return org


@pytest_asyncio.fixture
async def other_org(db: AsyncSession):
    org = Organization(name="Other Org", slug="other-org", plan="starter", seats=3)
    db.add(org)
    await db.commit()
    await db.refresh(org)
    return org


@pytest_asyncio.fixture
async def admin_user(db: AsyncSession, org: Organization):
    user = User(
        organization_id=org.id,
        email="admin@test.com",
        password_hash=hash_password("Test@12345"),
        full_name="Test Admin",
        role="admin",
        is_active=True,
        status="online",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@pytest_asyncio.fixture
async def agent_user(db: AsyncSession, org: Organization):
    user = User(
        organization_id=org.id,
        email="agent@test.com",
        password_hash=hash_password("Test@12345"),
        full_name="Test Agent",
        role="agent",
        is_active=True,
        status="online",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@pytest_asyncio.fixture
async def other_org_user(db: AsyncSession, other_org: Organization):
    user = User(
        organization_id=other_org.id,
        email="other@test.com",
        password_hash=hash_password("Test@12345"),
        full_name="Other Admin",
        role="admin",
        is_active=True,
        status="online",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def get_test_db():
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def client():
    fastapi_app.dependency_overrides[get_db] = get_test_db
    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    fastapi_app.dependency_overrides.clear()


def bearer_for(user: User) -> dict[str, str]:
    token = create_token(user, "access", timedelta(minutes=30))
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def auth_headers(admin_user: User):
    return bearer_for(admin_user)


@pytest_asyncio.fixture
async def agent_headers(agent_user: User):
    return bearer_for(agent_user)


@pytest_asyncio.fixture
async def other_auth_headers(other_org_user: User):
    return bearer_for(other_org_user)

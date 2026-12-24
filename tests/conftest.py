"""テスト用の DB。"""

import os
import tempfile
from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Final
from uuid import uuid4

import pytest

# アプリの `db` は 1 つで、つなぐ先は読み込まれたときに決まる。先に、テスト用の DB を指しておく。
DATABASE: Final = Path(tempfile.gettempdir()) / f"todo-{uuid4()}.db"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{DATABASE}"

from todo_takibiapi.db.models import Base  # noqa: E402
from todo_takibiapi.infra import engine  # noqa: E402


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def database() -> AsyncGenerator[None]:
    """テストごとに、テーブルだけがある空の DB を用意する。"""
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()
    DATABASE.unlink()

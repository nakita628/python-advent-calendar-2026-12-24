"""DB への接続。`db` はプロセスに 1 つだけで、どの service も同じものを使う。"""

import os
from typing import Final

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

# `bazel run` は別のディレクトリで動くので、リポジトリの場所はこの変数で受け取る。
_directory = os.environ.get("BUILD_WORKSPACE_DIRECTORY", ".")

engine: Final = create_async_engine(
    os.environ.get("DATABASE_URL", f"sqlite+aiosqlite:///{_directory}/todo.db")
)
# 取得した行は、セッションを閉じたあとにハンドラが読む。
db: Final = async_sessionmaker(engine, expire_on_commit=False)

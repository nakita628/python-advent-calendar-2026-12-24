"""`python -m todo_takibiapi` で起動した本物のサーバーが、1 つのポートで画面と API を配信するか。"""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
from sqlalchemy import create_engine

from todo_takibiapi.db.models import Base


def test_one_port_serves_the_page_and_the_api(tmp_path: Path) -> None:
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<!doctype html>")
    engine = create_engine(f"sqlite:///{tmp_path / 'todo.db'}")
    Base.metadata.create_all(engine)
    engine.dispose()
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    environment = {
        **os.environ,
        # Bazel では、パッケージの場所を知っているのはこのプロセスだけ。
        "PYTHONPATH": os.pathsep.join(sys.path),
        "PORT": str(port),
        "DATABASE_URL": f"sqlite+aiosqlite:///{tmp_path / 'todo.db'}",
        "STATIC_DIR": str(dist),
    }

    with (
        subprocess.Popen([sys.executable, "-m", "todo_takibiapi"], env=environment) as server,
        httpx.Client(base_url=f"http://127.0.0.1:{port}") as client,
    ):
        try:
            deadline = time.monotonic() + 30
            while True:
                assert server.poll() is None, "サーバーが起動せずに終了しました"
                assert time.monotonic() < deadline, "サーバーが応答しません"
                try:
                    page = client.get("/")
                    break
                except httpx.TransportError:
                    time.sleep(0.05)
            created = client.post("/api/todos", json={"title": "牛乳を買う"})
            todos = client.get("/api/todos")
        finally:
            server.terminate()

    assert (page.status_code, page.text) == (200, "<!doctype html>")
    assert created.status_code == 201
    assert todos.json() == [created.json()]

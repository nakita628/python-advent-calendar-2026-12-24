"""API と同じポートで、画面も配信する。"""

import importlib
from pathlib import Path

import pytest
from zopy_takibiapi import TakibiAPI

import todo_takibiapi

pytestmark = pytest.mark.anyio

INDEX = "<!doctype html><title>Todo</title>"


@pytest.fixture
def app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TakibiAPI:
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text(INDEX)
    (dist / "favicon.svg").write_text("<svg/>")
    (dist / "assets/index-abc123.js").write_text("console.log('todo')")
    (dist / "assets/index-abc123.css").write_text("body{}")
    (tmp_path / "secret.txt").write_text("dist の外")
    monkeypatch.setenv("STATIC_DIR", str(dist))
    return importlib.reload(todo_takibiapi).app  # 画面は、読み込まれたときに `STATIC_DIR` から読む


@pytest.mark.parametrize("path", ["/", "/index.html", "/todos/kx9a2b3c4d5e6f7g8h9i0j1k", "/todos"])
async def test_screens_are_the_index(app: TakibiAPI, path: str) -> None:
    res = await app.request(path)

    assert (res.status, res.text()) == (200, INDEX)
    assert res.headers == {
        "content-type": "text/html; charset=utf-8",
        "cache-control": "no-cache",
    }


@pytest.mark.parametrize(
    ("path", "content_type", "cache_control"),
    [
        (
            "/assets/index-abc123.js",
            "text/javascript; charset=utf-8",
            "public, max-age=31536000, immutable",
        ),
        (
            "/assets/index-abc123.css",
            "text/css; charset=utf-8",
            "public, max-age=31536000, immutable",
        ),
        ("/favicon.svg", "image/svg+xml", "no-cache"),
    ],
)
async def test_files(app: TakibiAPI, path: str, content_type: str, cache_control: str) -> None:
    res = await app.request(path)

    assert res.status == 200
    assert res.headers == {"content-type": content_type, "cache-control": cache_control}


@pytest.mark.parametrize(
    "path",
    [
        pytest.param("/assets/index-old.js", id="前のビルドのファイル"),
        pytest.param("/../secret.txt", id="dist の外"),
        pytest.param("/assets/../../secret.txt", id="dist の外（途中から）"),
    ],
)
async def test_missing_files_are_not_the_index(app: TakibiAPI, path: str) -> None:
    res = await app.request(path)

    assert res.status == 404
    assert res.headers["content-type"] == "application/problem+json"


async def test_api_comes_before_the_screens(app: TakibiAPI) -> None:
    document = await app.request("/api/openapi.json")
    nothing = await app.request("/api/nothing")

    assert (document.status, document.json()["info"]["title"]) == (200, "Todo API")
    assert (nothing.status, nothing.headers["content-type"]) == (404, "application/problem+json")


async def test_screens_are_read_only(app: TakibiAPI) -> None:
    assert (await app.request("/", method="HEAD")).status == 200
    assert (await app.request("/", method="POST", json={})).status == 404


async def test_api_works_without_a_build(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STATIC_DIR", str(tmp_path / "dist"))
    app = importlib.reload(todo_takibiapi).app

    assert (await app.request("/api/openapi.json")).status == 200
    assert (await app.request("/")).status == 404

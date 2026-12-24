"""API が契約どおりに動くか。"""

import asyncio
import logging
import re
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from zopy_takibiapi import Response

from todo_takibiapi import app, usecases
from todo_takibiapi.infra import engine

pytestmark = [pytest.mark.anyio, pytest.mark.usefixtures("database")]

UNKNOWN_ID = "kx9a2b3c4d5e6f7g8h9i0j1k"


async def create(title: str = "牛乳を買う") -> dict[str, Any]:
    res = await app.request("/api/todos", method="POST", json={"title": title})
    assert res.status == 201
    return res.json()


def problem(res: Response) -> dict[str, Any]:
    """エラー応答の本文。どのエラーにも共通することを確かめてから返す。"""
    assert res.headers["content-type"] == "application/problem+json"
    body = res.json()
    assert body["status"] == res.status
    return body


# ---------------------------------------------------------------- 作成と一覧


async def test_create() -> None:
    todo = await create("  牛乳を買う ")

    assert list(todo) == ["id", "title", "completed", "createdAt", "updatedAt"]
    assert re.fullmatch(r"[0-9a-z]{24}", todo["id"])
    assert todo["title"] == "牛乳を買う"
    assert todo["completed"] is False
    assert datetime.now(UTC) - datetime.fromisoformat(todo["createdAt"]) < timedelta(minutes=1)
    assert todo["updatedAt"] == todo["createdAt"]
    assert (await app.request(f"/api/todos/{todo['id']}")).json() == todo


async def test_list_is_empty_at_first() -> None:
    res = await app.request("/api/todos")

    assert (res.status, res.json()) == (200, [])


async def test_list_is_newest_first() -> None:
    todos: list[dict[str, Any]] = []
    for title in ("1", "2", "3"):
        todos.append(await create(title))
        await asyncio.sleep(0.002)  # 時刻はミリ秒までなので、同じ時刻にならないようにする

    assert (await app.request("/api/todos")).json() == todos[::-1]


@pytest.mark.parametrize(
    "title",
    [
        pytest.param("あ" * 200, id="200 文字"),
        pytest.param("😀" * 200, id="絵文字も 1 文字と数える"),
    ],
)
async def test_longest_title(title: str) -> None:
    assert (await create(title))["title"] == title


# ---------------------------------------------------------------- 更新


@pytest.mark.parametrize(
    ("changes", "title", "completed"),
    [
        pytest.param({"completed": True}, "牛乳を買う", True, id="完了フラグだけ"),
        pytest.param({"title": " 卵を買う "}, "卵を買う", False, id="タイトルだけ"),
        pytest.param({"title": "卵を買う", "completed": True}, "卵を買う", True, id="両方"),
        pytest.param({}, "牛乳を買う", False, id="どちらも渡さない"),
    ],
)
async def test_update_changes_only_what_is_given(
    changes: dict[str, Any], title: str, completed: bool
) -> None:
    other = await create("ほかの Todo")
    todo = await create()
    await asyncio.sleep(0.002)

    res = await app.request(f"/api/todos/{todo['id']}", method="PATCH", json=changes)

    assert res.status == 200
    updated = res.json()
    assert updated == {
        **todo,
        "title": title,
        "completed": completed,
        "updatedAt": updated["updatedAt"],
    }
    assert datetime.fromisoformat(updated["updatedAt"]) > datetime.fromisoformat(todo["updatedAt"])
    assert (await app.request(f"/api/todos/{todo['id']}")).json() == updated
    assert (await app.request(f"/api/todos/{other['id']}")).json() == other


# ---------------------------------------------------------------- 削除


async def test_delete() -> None:
    other = await create("ほかの Todo")
    todo = await create()

    res = await app.request(f"/api/todos/{todo['id']}", method="DELETE")

    assert (res.status, res.body) == (204, b"")
    assert (await app.request("/api/todos")).json() == [other]
    assert (await app.request(f"/api/todos/{todo['id']}", method="DELETE")).status == 404


# ---------------------------------------------------------------- エラー


@pytest.mark.parametrize(
    ("method", "body"), [("GET", None), ("PATCH", {"completed": True}), ("DELETE", None)]
)
async def test_unknown_todo(method: str, body: object) -> None:
    res = await app.request(f"/api/todos/{UNKNOWN_ID}", method=method, json=body)

    assert problem(res) == {
        "type": "/problems/not-found",
        "title": "見つかりません",
        "status": 404,
        "detail": "Todo が見つかりません",
        "instance": f"/api/todos/{UNKNOWN_ID}",
    }


@pytest.mark.parametrize(
    ("body", "message"),
    [
        pytest.param({}, "タイトルは文字列で指定してください", id="なし"),
        pytest.param({"title": None}, "タイトルは文字列で指定してください", id="null"),
        pytest.param({"title": 1}, "タイトルは文字列で指定してください", id="数"),
        pytest.param({"title": ""}, "タイトルは必須です", id="空"),
        pytest.param({"title": " \u3000\n"}, "タイトルは必須です", id="空白だけ"),
        pytest.param(
            {"title": "あ" * 201}, "タイトルは 200 文字以内で入力してください", id="201 文字"
        ),
    ],
)
async def test_invalid_title(body: object, message: str) -> None:
    res = await app.request("/api/todos", method="POST", json=body)

    detail = "リクエストの検証に失敗しました。問題のあった項目は `errors` を参照してください。"
    assert problem(res) == {
        "type": "/problems/validation-failed",
        "title": "検証に失敗しました",
        "status": 422,
        "detail": detail,
        "instance": "/api/todos",
        "errors": [{"field": "title", "message": message}],
    }
    assert (await app.request("/api/todos")).json() == []


async def test_invalid_update() -> None:
    todo = await create()

    res = await app.request(
        f"/api/todos/{todo['id']}", method="PATCH", json={"title": "", "completed": "yes"}
    )

    assert res.status == 422
    assert problem(res)["errors"] == [
        {"field": "title", "message": "タイトルは必須です"},
        {"field": "completed", "message": "完了フラグは真偽値で指定してください"},
    ]
    assert (await app.request(f"/api/todos/{todo['id']}")).json() == todo


async def test_null_is_not_a_way_to_leave_a_field_out() -> None:
    todo = await create()

    res = await app.request(
        f"/api/todos/{todo['id']}", method="PATCH", json={"title": None, "completed": None}
    )

    assert res.status == 422
    assert [error["field"] for error in problem(res)["errors"]] == ["title", "completed"]


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
@pytest.mark.parametrize("todo_id", ["ABC", "a-b", "a%20b"])
async def test_invalid_id(method: str, todo_id: str) -> None:
    body: dict[str, Any] | None = {} if method == "PATCH" else None
    res = await app.request(f"/api/todos/{todo_id}", method=method, json=body)

    assert res.status == 422
    assert problem(res)["errors"] == [
        {"field": "todoId", "message": "Todo ID の形式が不正です"},
    ]


@pytest.mark.parametrize(
    ("body", "content_type", "status"),
    [
        pytest.param(b"{", "application/json", 400, id="壊れた JSON"),
        pytest.param(b"", "application/json", 400, id="空"),
        pytest.param(b"title=a", "application/x-www-form-urlencoded", 415, id="フォーム"),
        pytest.param(b"[]", "application/json", 422, id="配列"),
        pytest.param(b'{"title": "a", "x": 1}', "application/json", 422, id="知らない項目"),
    ],
)
async def test_unusable_body(body: bytes, content_type: str, status: int) -> None:
    res = await app.request(
        "/api/todos", method="POST", body=body, headers={"content-type": content_type}
    )

    assert problem(res)["status"] == status
    assert (await app.request("/api/todos")).json() == []


@pytest.mark.parametrize(
    ("method", "path", "status"),
    [("GET", "/api/nothing", 404), ("GET", "/api/todos/a/b", 404), ("PUT", "/api/todos", 405)],
)
async def test_unknown_operation(method: str, path: str, status: int) -> None:
    res = await app.request(path, method=method)

    body = problem(res)
    assert (body["type"], body["status"], body["instance"]) == ("about:blank", status, path)


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        pytest.param("GET", "/api/todos", None, id="一覧"),
        pytest.param("POST", "/api/todos", {"title": "a"}, id="作成"),
        pytest.param("GET", f"/api/todos/{UNKNOWN_ID}", None, id="取得"),
        pytest.param("PATCH", f"/api/todos/{UNKNOWN_ID}", {}, id="更新"),
        pytest.param("DELETE", f"/api/todos/{UNKNOWN_ID}", None, id="削除"),
    ],
)
async def test_database_failure(
    method: str,
    path: str,
    body: object,
    caplog: pytest.LogCaptureFixture,
) -> None:
    async with engine.begin() as connection:
        await connection.exec_driver_sql("DROP TABLE todos")

    res = await app.request(path, method=method, json=body)

    # 原因はログにだけ残り、応答には出ない。
    assert problem(res) == {
        "type": "/problems/service-unavailable",
        "title": "サービス利用不可",
        "status": 503,
        "detail": "サービスが一時的に利用できません。時間をおいて再試行してください。",
        "instance": path,
    }
    [record] = [record for record in caplog.records if record.levelno == logging.ERROR]
    assert record.message == "データベースエラー"
    assert "no such table: todos" in caplog.text


@pytest.mark.parametrize(
    ("usecase", "method", "path", "body"),
    [
        pytest.param("read_todos", "GET", "/api/todos", None, id="一覧"),
        pytest.param("create_todo", "POST", "/api/todos", {"title": "a"}, id="作成"),
    ],
)
async def test_unexpected_exception(
    usecase: str,
    method: str,
    path: str,
    body: object,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fail(**_: object) -> None:
        raise RuntimeError("秘密の事情")

    monkeypatch.setattr(usecases, usecase, fail)

    res = await app.request(path, method=method, json=body)

    assert problem(res) == {
        "type": "/problems/internal-server-error",
        "title": "サーバー内部エラー",
        "status": 500,
        "detail": "予期しないエラーが発生しました。",
        "instance": path,
    }

"""Todo のハンドラ。検証済みのリクエストをユースケースに渡し、結果を JSON で返す。

成功を先に返し、残った失敗を `match` で受ける。受け漏れた失敗があると型エラーになる。
エラーは RFC 9457 の Problem Details（`application/problem+json`）で返す。

`c.json` は dict を契約のスキーマで確かめてから送るが、型の宣言は dict を認めていない。その 1 点だけ
型検査を外している。
"""

import logging

from returns.pipeline import is_successful
from zopy_takibiapi import Context

from todo_takibiapi import usecases
from todo_takibiapi.errors import DatabaseError, NotFoundError
from todo_takibiapi.routes import (
    deleteTodosTodoIdRoute,
    getTodosRoute,
    getTodosTodoIdRoute,
    patchTodosTodoIdRoute,
    postTodosRoute,
)

log = logging.getLogger(__name__)


async def getTodosRouteHandler(c: Context[getTodosRoute]):
    result = await usecases.read_todos()
    if is_successful(result):
        return c.json(
            [  # pyright: ignore[reportArgumentType]
                {
                    "id": todo.id,
                    "title": todo.title,
                    "completed": todo.completed,
                    "createdAt": todo.created_at,
                    "updatedAt": todo.updated_at,
                }
                for todo in result.unwrap()
            ],
            200,
        )
    match result.failure():
        case DatabaseError() as error:
            log.error("データベースエラー", exc_info=error.cause)
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/service-unavailable",
                    "title": "サービス利用不可",
                    "status": 503,
                    "detail": "サービスが一時的に利用できません。時間をおいて再試行してください。",
                    "instance": c.req.path,
                },
                503,
                {"content-type": "application/problem+json"},
            )


async def postTodosRouteHandler(c: Context[postTodosRoute]):
    body = c.req.valid("json")
    result = await usecases.create_todo({"title": body.title})
    if is_successful(result):
        todo = result.unwrap()
        return c.json(
            {  # pyright: ignore[reportArgumentType]
                "id": todo.id,
                "title": todo.title,
                "completed": todo.completed,
                "createdAt": todo.created_at,
                "updatedAt": todo.updated_at,
            },
            201,
        )
    match result.failure():
        case DatabaseError() as error:
            log.error("データベースエラー", exc_info=error.cause)
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/service-unavailable",
                    "title": "サービス利用不可",
                    "status": 503,
                    "detail": "サービスが一時的に利用できません。時間をおいて再試行してください。",
                    "instance": c.req.path,
                },
                503,
                {"content-type": "application/problem+json"},
            )


async def getTodosTodoIdRouteHandler(c: Context[getTodosTodoIdRoute]):
    param = c.req.valid("param")
    result = await usecases.read_todo({"todo_id": param.todoId})
    if is_successful(result):
        todo = result.unwrap()
        return c.json(
            {  # pyright: ignore[reportArgumentType]
                "id": todo.id,
                "title": todo.title,
                "completed": todo.completed,
                "createdAt": todo.created_at,
                "updatedAt": todo.updated_at,
            },
            200,
        )
    match result.failure():
        case NotFoundError() as error:
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/not-found",
                    "title": "見つかりません",
                    "status": 404,
                    "detail": error.message,
                    "instance": c.req.path,
                },
                404,
                {"content-type": "application/problem+json"},
            )
        case DatabaseError() as error:
            log.error("データベースエラー", exc_info=error.cause)
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/service-unavailable",
                    "title": "サービス利用不可",
                    "status": 503,
                    "detail": "サービスが一時的に利用できません。時間をおいて再試行してください。",
                    "instance": c.req.path,
                },
                503,
                {"content-type": "application/problem+json"},
            )


async def patchTodosTodoIdRouteHandler(c: Context[patchTodosTodoIdRoute]):
    param = c.req.valid("param")
    body = c.req.valid("json")
    result = await usecases.update_todo(
        {"todo_id": param.todoId, "title": body.title, "completed": body.completed}
    )
    if is_successful(result):
        todo = result.unwrap()
        return c.json(
            {  # pyright: ignore[reportArgumentType]
                "id": todo.id,
                "title": todo.title,
                "completed": todo.completed,
                "createdAt": todo.created_at,
                "updatedAt": todo.updated_at,
            },
            200,
        )
    match result.failure():
        case NotFoundError() as error:
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/not-found",
                    "title": "見つかりません",
                    "status": 404,
                    "detail": error.message,
                    "instance": c.req.path,
                },
                404,
                {"content-type": "application/problem+json"},
            )
        case DatabaseError() as error:
            log.error("データベースエラー", exc_info=error.cause)
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/service-unavailable",
                    "title": "サービス利用不可",
                    "status": 503,
                    "detail": "サービスが一時的に利用できません。時間をおいて再試行してください。",
                    "instance": c.req.path,
                },
                503,
                {"content-type": "application/problem+json"},
            )


async def deleteTodosTodoIdRouteHandler(c: Context[deleteTodosTodoIdRoute]):
    param = c.req.valid("param")
    result = await usecases.delete_todo({"todo_id": param.todoId})
    if is_successful(result):
        return c.body(status=204)
    match result.failure():
        case NotFoundError() as error:
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/not-found",
                    "title": "見つかりません",
                    "status": 404,
                    "detail": error.message,
                    "instance": c.req.path,
                },
                404,
                {"content-type": "application/problem+json"},
            )
        case DatabaseError() as error:
            log.error("データベースエラー", exc_info=error.cause)
            return c.json(
                {  # pyright: ignore[reportArgumentType]
                    "type": "/problems/service-unavailable",
                    "title": "サービス利用不可",
                    "status": 503,
                    "detail": "サービスが一時的に利用できません。時間をおいて再試行してください。",
                    "instance": c.req.path,
                },
                503,
                {"content-type": "application/problem+json"},
            )

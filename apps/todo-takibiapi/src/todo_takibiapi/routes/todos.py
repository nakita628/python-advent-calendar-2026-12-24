"""Todo の契約。リクエストとレスポンスの形と、操作。

検証も、レスポンスのエンコードも、OpenAPI 文書も、ここに書いたものから作られる。フロントエンドの
クライアントは、その文書から生成する。
"""

from typing import Final

from zopy_takibiapi import OpenAPIObject, ResponseConfig, createRoute, z

from todo_takibiapi.constants import (
    COMPLETED_NOT_BOOLEAN,
    TITLE_MAX_LENGTH,
    TITLE_NOT_STRING,
    TITLE_REQUIRED,
    TITLE_TOO_LONG,
    TODO_ID_INVALID,
)

# ---------------------------------------------------------------- Todo

_title = (
    z.string({"error": TITLE_NOT_STRING})
    .trim()
    .min(1, TITLE_REQUIRED)
    .max(TITLE_MAX_LENGTH, TITLE_TOO_LONG)
    .openapi({"description": "タイトル（やること）"})
)


class TodoParams(z.StrictObject):
    todoId = z.cuid2({"error": TODO_ID_INVALID}).openapi({"description": "Todo ID"})


class Todo(
    OpenAPIObject,
    openapi={
        "id": "Todo",
        "description": "Todo（ワイヤ表現）",
        "example": {
            "id": "kx9a2b3c4d5e6f7g8h9i0j1k",
            "title": "牛乳を買う",
            "completed": False,
            "createdAt": "2026-07-18T00:00:00.000Z",
            "updatedAt": "2026-07-18T00:00:00.000Z",
        },
    },
):
    id = z.cuid2().openapi({"description": "Todo ID"})
    title = z.string().openapi({"description": "タイトル（やること）"})
    completed = z.boolean().openapi({"description": "完了フラグ"})
    # `datetime` は JSON では ISO 8601 の文字列になる。
    createdAt = z.date().openapi(
        {"type": "string", "format": "date-time", "description": "作成日時（ISO 8601）"}
    )
    updatedAt = z.date().openapi(
        {"type": "string", "format": "date-time", "description": "最終更新日時（ISO 8601）"}
    )


TodoList = z.array(Todo).openapi("TodoList", {"description": "Todo 一覧（新しい順）"})


class CreateTodoRequest(
    OpenAPIObject,
    openapi={
        "id": "CreateTodoRequest",
        "description": "Todo 作成リクエスト",
        "example": {"title": "牛乳を買う"},
    },
):
    title = _title


class UpdateTodoRequest(
    OpenAPIObject,
    openapi={
        "id": "UpdateTodoRequest",
        "description": "Todo 部分更新リクエスト。渡した項目だけが変わる",
        "example": {"title": "オーツミルクを買う", "completed": True},
    },
):
    title = _title.exactOptional()
    completed = (
        z.boolean({"error": COMPLETED_NOT_BOOLEAN})
        .openapi({"description": "完了フラグ"})
        .exactOptional()
    )


# ---------------------------------------------------------------- エラー（RFC 9457）


class FieldError(
    OpenAPIObject,
    openapi={
        "id": "FieldError",
        "description": "検証に失敗した項目 1 件",
        "example": {"field": "title", "message": TITLE_REQUIRED},
    },
):
    field = z.string().openapi({"description": "項目のドット区切りパス"})
    message = z.string().openapi({"description": "エラーメッセージ"})


class ValidationProblem(
    OpenAPIObject,
    openapi={"id": "ValidationProblem", "description": "リクエストの検証に失敗した"},
):
    type = z.literal("/problems/validation-failed")
    title = z.literal("検証に失敗しました")
    status = z.literal(422)
    detail = z.string()
    instance = z.string()
    errors = z.array(FieldError)


ValidationProblemResponse: Final[ResponseConfig[ValidationProblem]] = {
    "description": "Unprocessable Content",
    "content": {"application/problem+json": {"schema": ValidationProblem}},
}


class NotFoundProblem(
    OpenAPIObject,
    openapi={"id": "NotFoundProblem", "description": "対象が存在しない"},
):
    type = z.literal("/problems/not-found")
    title = z.literal("見つかりません")
    status = z.literal(404)
    detail = z.string()
    instance = z.string()


NotFoundProblemResponse: Final[ResponseConfig[NotFoundProblem]] = {
    "description": "Not Found",
    "content": {"application/problem+json": {"schema": NotFoundProblem}},
}


class InternalServerProblem(
    OpenAPIObject,
    openapi={"id": "InternalServerProblem", "description": "想定外のサーバー障害"},
):
    type = z.literal("/problems/internal-server-error")
    title = z.literal("サーバー内部エラー")
    status = z.literal(500)
    detail = z.string()
    instance = z.string()


InternalServerProblemResponse: Final[ResponseConfig[InternalServerProblem]] = {
    "description": "Internal Server Error",
    "content": {"application/problem+json": {"schema": InternalServerProblem}},
}


class ServiceUnavailableProblem(
    OpenAPIObject,
    openapi={"id": "ServiceUnavailableProblem", "description": "DB へ到達できない"},
):
    type = z.literal("/problems/service-unavailable")
    title = z.literal("サービス利用不可")
    status = z.literal(503)
    detail = z.string()
    instance = z.string()


ServiceUnavailableProblemResponse: Final[ResponseConfig[ServiceUnavailableProblem]] = {
    "description": "Service Unavailable",
    "content": {"application/problem+json": {"schema": ServiceUnavailableProblem}},
}


# ---------------------------------------------------------------- 操作
# 名前はメソッドとパスから付ける。`PATCH /todos/{todoId}` なら `patchTodosTodoIdRoute`。


class getTodosRoute(
    createRoute(
        {
            "method": "get",
            "path": "/todos",
            "tags": ["todos"],
            "operationId": "readTodos",
            "description": "Todo を一覧する（新しい順）。",
            "responses": {
                200: {
                    "description": "Todo 一覧",
                    "content": {"application/json": {"schema": TodoList}},
                },
                500: InternalServerProblemResponse,
                503: ServiceUnavailableProblemResponse,
            },
        }
    )
): ...


class postTodosRoute(
    createRoute(
        {
            "method": "post",
            "path": "/todos",
            "tags": ["todos"],
            "operationId": "createTodo",
            "description": "Todo を作成する。",
            "request": {
                "body": {
                    "content": {"application/json": {"schema": CreateTodoRequest}},
                    "required": True,
                },
            },
            "responses": {
                201: {
                    "description": "作成された Todo",
                    "content": {"application/json": {"schema": Todo}},
                },
                422: ValidationProblemResponse,
                500: InternalServerProblemResponse,
                503: ServiceUnavailableProblemResponse,
            },
        }
    )
): ...


class getTodosTodoIdRoute(
    createRoute(
        {
            "method": "get",
            "path": "/todos/{todoId}",
            "tags": ["todos"],
            "operationId": "readTodo",
            "description": "Todo を 1 件取得する。存在しなければ 404。",
            "request": {"params": TodoParams},
            "responses": {
                200: {
                    "description": "Todo",
                    "content": {"application/json": {"schema": Todo}},
                },
                404: NotFoundProblemResponse,
                422: ValidationProblemResponse,
                500: InternalServerProblemResponse,
                503: ServiceUnavailableProblemResponse,
            },
        }
    )
): ...


class patchTodosTodoIdRoute(
    createRoute(
        {
            "method": "patch",
            "path": "/todos/{todoId}",
            "tags": ["todos"],
            "operationId": "updateTodo",
            "description": "Todo を部分更新する（タイトル / 完了フラグ）。存在しなければ 404。",
            "request": {
                "params": TodoParams,
                "body": {
                    "content": {"application/json": {"schema": UpdateTodoRequest}},
                    "required": True,
                },
            },
            "responses": {
                200: {
                    "description": "更新された Todo",
                    "content": {"application/json": {"schema": Todo}},
                },
                404: NotFoundProblemResponse,
                422: ValidationProblemResponse,
                500: InternalServerProblemResponse,
                503: ServiceUnavailableProblemResponse,
            },
        }
    )
): ...


class deleteTodosTodoIdRoute(
    createRoute(
        {
            "method": "delete",
            "path": "/todos/{todoId}",
            "tags": ["todos"],
            "operationId": "deleteTodo",
            "description": "Todo を削除する。存在しなければ 404。",
            "request": {"params": TodoParams},
            "responses": {
                204: {"description": "削除した"},
                404: NotFoundProblemResponse,
                422: ValidationProblemResponse,
                500: InternalServerProblemResponse,
                503: ServiceUnavailableProblemResponse,
            },
        }
    )
): ...

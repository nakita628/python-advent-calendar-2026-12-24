from zopy_takibiapi import OpenAPIObject, createRoute, z

from todo_takibiapi.db import TodoId, TodoTitle

TodoIdSchema: z.ZodType[TodoId] = (
    z.cuid2({"error": "Todo ID の形式が不正です"}).brand(TodoId).openapi({"description": "Todo ID"})
)

TodoTitleSchema: z.ZodType[TodoTitle] = (
    z.string({"error": "タイトルは文字列で指定してください"})
    .trim()
    .min(1, "タイトルは必須です")
    .max(200, "タイトルは 200 文字以内で入力してください")
    .brand(TodoTitle)
    .openapi({"description": "タイトル（やること）"})
)


class TodoSchema(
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
    id = TodoIdSchema
    title = z.string().openapi({"description": "タイトル（やること）"})
    completed = z.boolean().openapi({"description": "完了フラグ"})
    createdAt = z.date().openapi(
        {"type": "string", "format": "date-time", "description": "作成日時（ISO 8601）"}
    )
    updatedAt = z.date().openapi(
        {"type": "string", "format": "date-time", "description": "最終更新日時（ISO 8601）"}
    )


TodoListSchema = z.array(TodoSchema).openapi("TodoList", {"description": "Todo 一覧（新しい順）"})


class InternalServerProblemSchema(
    OpenAPIObject,
    openapi={"id": "InternalServerProblem", "description": "想定外のサーバー障害"},
):
    type = z.literal("/problems/internal-server-error")
    title = z.literal("サーバー内部エラー")
    status = z.literal(500)
    detail = z.string()
    instance = z.string()


class ServiceUnavailableProblemSchema(
    OpenAPIObject,
    openapi={"id": "ServiceUnavailableProblem", "description": "DB へ到達できない"},
):
    type = z.literal("/problems/service-unavailable")
    title = z.literal("サービス利用不可")
    status = z.literal(503)
    detail = z.string()
    instance = z.string()


class NotFoundProblemSchema(
    OpenAPIObject,
    openapi={"id": "NotFoundProblem", "description": "対象が存在しない"},
):
    type = z.literal("/problems/not-found")
    title = z.literal("見つかりません")
    status = z.literal(404)
    detail = z.string()
    instance = z.string()


class FieldErrorSchema(
    OpenAPIObject,
    openapi={
        "id": "FieldError",
        "description": "検証に失敗した項目 1 件",
        "example": {"field": "title", "message": "タイトルは必須です"},
    },
):
    field = z.string().openapi({"description": "項目のドット区切りパス"})
    message = z.string().openapi({"description": "エラーメッセージ"})


class ValidationProblemSchema(
    OpenAPIObject,
    openapi={"id": "ValidationProblem", "description": "リクエストの検証に失敗した"},
):
    type = z.literal("/problems/validation-failed")
    title = z.literal("検証に失敗しました")
    status = z.literal(422)
    detail = z.string()
    instance = z.string()
    errors = z.array(FieldErrorSchema)


class CreateTodoRequestSchema(
    OpenAPIObject,
    openapi={
        "id": "CreateTodoRequest",
        "description": "Todo 作成リクエスト",
        "example": {"title": "牛乳を買う"},
    },
):
    title = TodoTitleSchema


class UpdateTodoRequestSchema(
    OpenAPIObject,
    openapi={
        "id": "UpdateTodoRequest",
        "description": "Todo 部分更新リクエスト。渡した項目だけが変わる",
        "example": {"title": "オーツミルクを買う", "completed": True},
    },
):
    title = TodoTitleSchema.exactOptional()
    completed = (
        z.boolean({"error": "完了フラグは真偽値で指定してください"})
        .openapi({"description": "完了フラグ"})
        .exactOptional()
    )


class TodoParamsSchema(z.StrictObject):
    todoId = TodoIdSchema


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
                    "content": {"application/json": {"schema": TodoListSchema}},
                },
                500: {
                    "description": "Internal Server Error",
                    "content": {
                        "application/problem+json": {"schema": InternalServerProblemSchema}
                    },
                },
                503: {
                    "description": "Service Unavailable",
                    "content": {
                        "application/problem+json": {"schema": ServiceUnavailableProblemSchema}
                    },
                },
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
                    "content": {"application/json": {"schema": CreateTodoRequestSchema}},
                    "required": True,
                },
            },
            "responses": {
                201: {
                    "description": "作成された Todo",
                    "content": {"application/json": {"schema": TodoSchema}},
                },
                422: {
                    "description": "Unprocessable Content",
                    "content": {"application/problem+json": {"schema": ValidationProblemSchema}},
                },
                500: {
                    "description": "Internal Server Error",
                    "content": {
                        "application/problem+json": {"schema": InternalServerProblemSchema}
                    },
                },
                503: {
                    "description": "Service Unavailable",
                    "content": {
                        "application/problem+json": {"schema": ServiceUnavailableProblemSchema}
                    },
                },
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
            "request": {"params": TodoParamsSchema},
            "responses": {
                200: {
                    "description": "Todo",
                    "content": {"application/json": {"schema": TodoSchema}},
                },
                404: {
                    "description": "Not Found",
                    "content": {"application/problem+json": {"schema": NotFoundProblemSchema}},
                },
                422: {
                    "description": "Unprocessable Content",
                    "content": {"application/problem+json": {"schema": ValidationProblemSchema}},
                },
                500: {
                    "description": "Internal Server Error",
                    "content": {
                        "application/problem+json": {"schema": InternalServerProblemSchema}
                    },
                },
                503: {
                    "description": "Service Unavailable",
                    "content": {
                        "application/problem+json": {"schema": ServiceUnavailableProblemSchema}
                    },
                },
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
                "params": TodoParamsSchema,
                "body": {
                    "content": {"application/json": {"schema": UpdateTodoRequestSchema}},
                    "required": True,
                },
            },
            "responses": {
                200: {
                    "description": "更新された Todo",
                    "content": {"application/json": {"schema": TodoSchema}},
                },
                404: {
                    "description": "Not Found",
                    "content": {"application/problem+json": {"schema": NotFoundProblemSchema}},
                },
                422: {
                    "description": "Unprocessable Content",
                    "content": {"application/problem+json": {"schema": ValidationProblemSchema}},
                },
                500: {
                    "description": "Internal Server Error",
                    "content": {
                        "application/problem+json": {"schema": InternalServerProblemSchema}
                    },
                },
                503: {
                    "description": "Service Unavailable",
                    "content": {
                        "application/problem+json": {"schema": ServiceUnavailableProblemSchema}
                    },
                },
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
            "request": {"params": TodoParamsSchema},
            "responses": {
                204: {"description": "削除した"},
                404: {
                    "description": "Not Found",
                    "content": {"application/problem+json": {"schema": NotFoundProblemSchema}},
                },
                422: {
                    "description": "Unprocessable Content",
                    "content": {"application/problem+json": {"schema": ValidationProblemSchema}},
                },
                500: {
                    "description": "Internal Server Error",
                    "content": {
                        "application/problem+json": {"schema": InternalServerProblemSchema}
                    },
                },
                503: {
                    "description": "Service Unavailable",
                    "content": {
                        "application/problem+json": {"schema": ServiceUnavailableProblemSchema}
                    },
                },
            },
        }
    )
): ...

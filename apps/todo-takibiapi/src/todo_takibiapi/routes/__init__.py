"""契約。操作と、リクエスト・レスポンスの形。"""

from todo_takibiapi.routes.todos import (
    CreateTodoRequest,
    FieldError,
    InternalServerProblem,
    NotFoundProblem,
    ServiceUnavailableProblem,
    Todo,
    TodoList,
    TodoParams,
    UpdateTodoRequest,
    ValidationProblem,
    deleteTodosTodoIdRoute,
    getTodosRoute,
    getTodosTodoIdRoute,
    patchTodosTodoIdRoute,
    postTodosRoute,
)

__all__ = [
    "CreateTodoRequest",
    "FieldError",
    "InternalServerProblem",
    "NotFoundProblem",
    "ServiceUnavailableProblem",
    "Todo",
    "TodoList",
    "TodoParams",
    "UpdateTodoRequest",
    "ValidationProblem",
    "deleteTodosTodoIdRoute",
    "getTodosRoute",
    "getTodosTodoIdRoute",
    "patchTodosTodoIdRoute",
    "postTodosRoute",
]

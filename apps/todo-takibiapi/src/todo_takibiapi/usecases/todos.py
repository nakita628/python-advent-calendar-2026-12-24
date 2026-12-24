"""Todo の一覧・取得・作成・更新・削除。"""

from collections.abc import Sequence
from typing import ReadOnly, TypedDict

from returns.methods import unwrap_or_failure
from returns.result import Failure, Result, Success

from todo_takibiapi import services
from todo_takibiapi.db import Todo, TodoId, TodoTitle
from todo_takibiapi.errors import DatabaseError, NotFoundError


async def read_todos() -> Result[Sequence[Todo], DatabaseError]:
    """Todo を新しい順に全件返す。"""
    return await services.read_todos()


class ReadTodoInput(TypedDict):
    """Todo を 1 件取得するための入力。"""

    todo_id: ReadOnly[TodoId]


async def read_todo(input: ReadTodoInput) -> Result[Todo, NotFoundError | DatabaseError]:
    """Todo を 1 件返す。"""
    match unwrap_or_failure(await services.read_todo({"todo_id": input["todo_id"]})):
        case None:
            return Failure(NotFoundError(message="Todo が見つかりません"))
        case DatabaseError() as error:
            return Failure(error)
        case todo:
            return Success(todo)


class CreateTodoInput(TypedDict):
    """Todo を作成するための入力。"""

    title: ReadOnly[TodoTitle]


async def create_todo(input: CreateTodoInput) -> Result[Todo, DatabaseError]:
    """Todo を作成する。"""
    return await services.create_todo({"title": input["title"]})


class UpdateTodoInput(TypedDict):
    """Todo を部分更新するための入力。`None` の項目は変えない。"""

    todo_id: ReadOnly[TodoId]
    title: ReadOnly[TodoTitle | None]
    completed: ReadOnly[bool | None]


async def update_todo(input: UpdateTodoInput) -> Result[Todo, NotFoundError | DatabaseError]:
    """Todo を部分更新する。`None` の項目は変えない。"""
    match unwrap_or_failure(
        await services.update_todo(
            {"todo_id": input["todo_id"], "title": input["title"], "completed": input["completed"]}
        )
    ):
        case None:
            return Failure(NotFoundError(message="Todo が見つかりません"))
        case DatabaseError() as error:
            return Failure(error)
        case todo:
            return Success(todo)


class DeleteTodoInput(TypedDict):
    """Todo を削除するための入力。"""

    todo_id: ReadOnly[TodoId]


async def delete_todo(input: DeleteTodoInput) -> Result[TodoId, NotFoundError | DatabaseError]:
    """Todo を削除し、その ID を返す。"""
    match unwrap_or_failure(await services.delete_todo({"todo_id": input["todo_id"]})):
        case None:
            return Failure(NotFoundError(message="Todo が見つかりません"))
        case DatabaseError() as error:
            return Failure(error)
        case deleted:
            return Success(deleted)

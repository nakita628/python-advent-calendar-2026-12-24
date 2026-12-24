"""Todo の一覧・取得・作成・更新・削除。"""

from collections.abc import Sequence

from returns.methods import unwrap_or_failure
from returns.result import Failure, Result, Success

from todo_takibiapi import services
from todo_takibiapi.db import Todo, TodoId, TodoTitle
from todo_takibiapi.errors import DatabaseError, NotFoundError


async def read_todos() -> Result[Sequence[Todo], DatabaseError]:
    """Todo を新しい順に全件返す。"""
    return await services.read_todos()


async def read_todo(*, todo_id: TodoId) -> Result[Todo, NotFoundError | DatabaseError]:
    """Todo を 1 件返す。"""
    match unwrap_or_failure(await services.read_todo(todo_id=todo_id)):
        case None:
            return Failure(NotFoundError(message="Todo が見つかりません"))
        case DatabaseError() as error:
            return Failure(error)
        case todo:
            return Success(todo)


async def create_todo(*, title: TodoTitle) -> Result[Todo, DatabaseError]:
    """Todo を作成する。"""
    return await services.create_todo(title=title)


async def update_todo(
    *, todo_id: TodoId, title: TodoTitle | None, completed: bool | None
) -> Result[Todo, NotFoundError | DatabaseError]:
    """Todo を部分更新する。`None` の項目は変えない。"""
    match unwrap_or_failure(
        await services.update_todo(todo_id=todo_id, title=title, completed=completed)
    ):
        case None:
            return Failure(NotFoundError(message="Todo が見つかりません"))
        case DatabaseError() as error:
            return Failure(error)
        case todo:
            return Success(todo)


async def delete_todo(*, todo_id: TodoId) -> Result[TodoId, NotFoundError | DatabaseError]:
    """Todo を削除し、その ID を返す。"""
    match unwrap_or_failure(await services.delete_todo(todo_id=todo_id)):
        case None:
            return Failure(NotFoundError(message="Todo が見つかりません"))
        case DatabaseError() as error:
            return Failure(error)
        case deleted:
            return Success(deleted)

"""`todos` テーブルの読み書き。"""

from collections.abc import Sequence

from returns.result import Failure, Result, Success
from sqlalchemy import delete, select, update
from sqlalchemy.exc import SQLAlchemyError

from todo_takibiapi.db import Todo, TodoId, TodoTitle, utc_now
from todo_takibiapi.errors import DatabaseError
from todo_takibiapi.infra import db


async def read_todos() -> Result[Sequence[Todo], DatabaseError]:
    """新しい順に全件取得する。同じ時刻の行は `id` で順序を決める。"""
    try:
        async with db() as session:
            todos = await session.scalars(
                select(Todo).order_by(Todo.created_at.desc(), Todo.id.desc())
            )
            return Success(todos.all())
    except SQLAlchemyError as cause:
        return Failure(DatabaseError(cause=cause))


async def read_todo(*, todo_id: TodoId) -> Result[Todo | None, DatabaseError]:
    """1 件取得する。該当なしなら `None`。"""
    try:
        async with db() as session:
            return Success(await session.get(Todo, todo_id))
    except SQLAlchemyError as cause:
        return Failure(DatabaseError(cause=cause))


async def create_todo(*, title: TodoTitle) -> Result[Todo, DatabaseError]:
    """1 件挿入し、作成された行を返す。作成日時と更新日時は同じ時刻になる。"""
    now = utc_now()
    todo = Todo(title=title, created_at=now, updated_at=now)
    try:
        async with db.begin() as session:
            session.add(todo)
    except SQLAlchemyError as cause:
        return Failure(DatabaseError(cause=cause))
    return Success(todo)


async def update_todo(
    *, todo_id: TodoId, title: TodoTitle | None, completed: bool | None
) -> Result[Todo | None, DatabaseError]:
    """渡された項目だけを更新し、更新後の行を返す。該当なしなら `None`。

    読んでから書くのではなく 1 つの `UPDATE` にする。別の項目への更新が同時に来ても、
    互いの変更を上書きしない。
    """
    values = {"title": title, "completed": completed}
    try:
        async with db.begin() as session:
            todo = await session.scalar(
                update(Todo)
                .where(Todo.id == todo_id)
                .values({name: value for name, value in values.items() if value is not None})
                .values(updated_at=utc_now())
                .returning(Todo)
            )
            return Success(todo)
    except SQLAlchemyError as cause:
        return Failure(DatabaseError(cause=cause))


async def delete_todo(*, todo_id: TodoId) -> Result[TodoId | None, DatabaseError]:
    """1 件削除し、その ID を返す。該当なしなら `None`。"""
    try:
        async with db.begin() as session:
            deleted = await session.scalar(
                delete(Todo).where(Todo.id == todo_id).returning(Todo.id)
            )
            return Success(None if deleted is None else TodoId(deleted))
    except SQLAlchemyError as cause:
        return Failure(DatabaseError(cause=cause))

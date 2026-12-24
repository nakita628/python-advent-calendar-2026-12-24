"""API の操作。1 操作につき 1 関数で、起こりうる失敗を戻り値の型に並べる。"""

from todo_takibiapi.usecases.todos import (
    create_todo,
    delete_todo,
    read_todo,
    read_todos,
    update_todo,
)

__all__ = ["create_todo", "delete_todo", "read_todo", "read_todos", "update_todo"]

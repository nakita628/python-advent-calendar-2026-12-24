from sqlalchemy import Dialect, Index, String, Text, TypeDecorator, text
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from typing import Any, Optional
from datetime import datetime, timezone
import cuid2


class UtcDateTime(TypeDecorator[datetime]):
    impl = String
    cache_ok = True

    def process_bind_param(self, value: Optional[datetime], dialect: Dialect) -> Optional[str]:
        if value is None:
            return None
        aware = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        return aware.astimezone(timezone.utc).isoformat(timespec="milliseconds")

    def process_result_value(self, value: Optional[str], dialect: Dialect) -> Optional[datetime]:
        if value is None:
            return None
        read = datetime.fromisoformat(value)
        return read.replace(tzinfo=timezone.utc) if read.tzinfo is None else read.astimezone(timezone.utc)


@compiles(UtcDateTime)
def utc_date_time_ddl(type_: UtcDateTime, compiler: Any, **kw: Any) -> str:
    return "DATETIME"


def utc_now() -> datetime:
    now = datetime.now(timezone.utc)
    return now.replace(microsecond=now.microsecond // 1000 * 1000)


class Base(DeclarativeBase):
    type_annotation_map = {datetime: UtcDateTime, str: Text}


class Todo(Base):
    """やること 1 件"""

    __tablename__ = "todos"

    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: cuid2.create_id())
    """Todo ID（サーバーが発行する cuid2）"""
    title: Mapped[str]
    """タイトル（やること）"""
    completed: Mapped[bool] = mapped_column(default=False, server_default=text("false"))
    """完了フラグ"""
    created_at: Mapped[datetime] = mapped_column(default=utc_now, server_default=text("CURRENT_TIMESTAMP"))
    """作成日時"""
    updated_at: Mapped[datetime] = mapped_column(default=utc_now, onupdate=utc_now)
    """最終更新日時"""

    __table_args__ = (
        Index("todos_created_at_id_idx", "created_at", "id"),
    )

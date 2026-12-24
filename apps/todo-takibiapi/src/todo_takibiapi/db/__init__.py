"""テーブル。`models.py` は hekireki が `schema.prisma` から生成する（`pnpm hekireki`）。"""

from typing import NewType

from todo_takibiapi.db.models import Todo, utc_now

# 検証を通った値の型（ブランド）。`routes` のスキーマが付け、`services` まで運ぶ。
TodoId = NewType("TodoId", str)
TodoTitle = NewType("TodoTitle", str)

__all__ = ["Todo", "TodoId", "TodoTitle", "utc_now"]

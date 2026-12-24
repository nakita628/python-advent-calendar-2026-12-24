"""起こりうる失敗。例外として投げず、`Failure` に入れて返す値。"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DatabaseError:
    """DB の読み書きに失敗した。"""

    cause: Exception


@dataclass(frozen=True, slots=True)
class NotFoundError:
    """対象が存在しない。"""

    message: str

"""固定値。どの層からも使えて、どの層にも依存しない。"""

from typing import Final

API_PREFIX: Final = "/api"

TITLE_MAX_LENGTH: Final = 200

# 検証エラーのメッセージ
TITLE_NOT_STRING: Final = "タイトルは文字列で指定してください"
TITLE_REQUIRED: Final = "タイトルは必須です"
TITLE_TOO_LONG: Final = f"タイトルは {TITLE_MAX_LENGTH} 文字以内で入力してください"
COMPLETED_NOT_BOOLEAN: Final = "完了フラグは真偽値で指定してください"
TODO_ID_INVALID: Final = "Todo ID の形式が不正です"

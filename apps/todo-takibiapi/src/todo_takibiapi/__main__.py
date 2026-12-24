"""`python -m todo_takibiapi`: アプリを起動する。

Granian の RSGI で動かす。設定は環境変数 `HOST`、`PORT`、`STATIC_DIR`、`DATABASE_URL`。
"""

import logging
import os

from granian.constants import Interfaces
from granian.server import Server

from todo_takibiapi import STATIC_DIR

if __name__ == "__main__":
    if not (STATIC_DIR / "index.html").is_file():
        logging.warning("%s に画面がないので、API だけを配信します（pnpm build）", STATIC_DIR)
    Server(
        "todo_takibiapi:app",
        interface=Interfaces.RSGI,
        address=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8000")),
        log_access=True,
    ).serve()

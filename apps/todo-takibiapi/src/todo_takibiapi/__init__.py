"""TakibiAPI の Todo アプリ。画面と API（`/api`）を 1 つのポートで配信する。

https://github.com/nakita628/zod-openapi-hono-todo の `src/api/index.ts` に当たる。操作とハンドラを
結び、操作の外で起きるエラーへの応答もここに書く。
"""

import os
from mimetypes import MimeTypes
from pathlib import Path
from typing import Any, Final

from takibi_swagger_ui import swaggerUI
from zopy_takibiapi import Context, Next, Response, TakibiAPI

from todo_takibiapi.constants import API_PREFIX
from todo_takibiapi.handlers import (
    deleteTodosTodoIdRouteHandler,
    getTodosRouteHandler,
    getTodosTodoIdRouteHandler,
    patchTodosTodoIdRouteHandler,
    postTodosRouteHandler,
)
from todo_takibiapi.routes import (
    deleteTodosTodoIdRoute,
    getTodosRoute,
    getTodosTodoIdRoute,
    patchTodosTodoIdRoute,
    postTodosRoute,
)

api = TakibiAPI()


@api.use
async def _(c: Context[Any], next: Next) -> Response:
    """検証エラーを契約の `ValidationProblem` にする。

    TakibiAPI は 422 を自前の形で返し、`@hono/zod-openapi` の `defaultHook` に当たる差し替え口を
    持たない。そこで、返ってきた 422 を書き換える（ハンドラが自分で 422 を返すことはない）。
    """
    res = await next()
    if res.status != 422:
        return res
    return c.json(
        {
            "type": "/problems/validation-failed",
            "title": "検証に失敗しました",
            "status": 422,
            "detail": "リクエストの検証に失敗しました。"
            "問題のあった項目は `errors` を参照してください。",
            "instance": c.req.path,
            "errors": [
                {"field": error["path"], "message": error["message"]}
                for error in res.json()["errors"]
            ],
        },
        422,
        {"content-type": "application/problem+json"},
    )


# 想定外の例外。トレースバックは TakibiAPI がログに残している。
api.onError(
    lambda c: c.json(
        {
            "type": "/problems/internal-server-error",
            "title": "サーバー内部エラー",
            "status": 500,
            "detail": "予期しないエラーが発生しました。",
            "instance": c.req.path,
        },
        500,
        {"content-type": "application/problem+json"},
    )
)

# 操作が無いパス。「Todo が無い」とは別のことなので、契約の `NotFoundProblem` は名乗らない。
api.notFound(
    lambda c: c.json(
        {
            "type": "about:blank",
            "title": "Not Found",
            "status": 404,
            "detail": f"{c.req.method} {c.req.path} という操作はありません",
            "instance": c.req.path,
        },
        404,
        {"content-type": "application/problem+json"},
    )
)

api.openapi(getTodosRoute, getTodosRouteHandler)
api.openapi(postTodosRoute, postTodosRouteHandler)
api.openapi(getTodosTodoIdRoute, getTodosTodoIdRouteHandler)
api.openapi(patchTodosTodoIdRoute, patchTodosTodoIdRouteHandler)
api.openapi(deleteTodosTodoIdRoute, deleteTodosTodoIdRouteHandler)
api.doc(
    "/openapi.json",
    {
        "openapi": "3.1.0",
        "info": {"title": "Todo API", "version": "1.0.0"},
        "servers": [{"url": API_PREFIX}],
    },
)
api.use(
    swaggerUI({"title": "Todo API", "url": f"{API_PREFIX}/openapi.json", "version": "5.36.0"}),
    prefix="/ui",
)

app = TakibiAPI().route(API_PREFIX, api)

# 画面（`apps/frontend` をビルドしたもの）。起動時にすべて読み込む。
STATIC_DIR: Final = Path(os.environ.get("STATIC_DIR", "apps/frontend/dist"))
_files = {
    f"/{file.relative_to(STATIC_DIR).as_posix()}": file.read_bytes()
    for file in STATIC_DIR.rglob("*")
    if file.is_file()
}
# `mimetypes.guess_type` と違い、マシンごとの設定ファイルに左右されない。
_mimes = MimeTypes()


@app.notFound
def _(c: Context[Any]) -> Response | None:
    """API ではないパスには、画面を返す。

    - ファイルがあるパスは、そのファイル
    - 画面の URL（`/todos/xxx`）は `index.html`。どの画面かはブラウザ側のルーターが決める
    - 無いファイル（`/assets/old.js`）は 404。HTML を返すと、スクリプトとして読まれて壊れる
    """
    path = c.req.path
    if path not in _files and "." not in path.rpartition("/")[2]:
        path = "/index.html"
    if c.req.method not in ("GET", "HEAD") or path not in _files:
        return None
    media_type = _mimes.guess_type(path)[0] or "application/octet-stream"
    if media_type.startswith("text/"):
        media_type += "; charset=utf-8"
    # Vite は assets/ のファイル名に内容のハッシュを入れるので、変わることがない。
    cached = path.startswith("/assets/")
    return Response(
        _files[path],
        headers={
            "content-type": media_type,
            "cache-control": "public, max-age=31536000, immutable" if cached else "no-cache",
        },
    )

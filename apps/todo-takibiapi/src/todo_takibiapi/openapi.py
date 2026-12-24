"""`python -m todo_takibiapi.openapi`: API の OpenAPI 文書を標準出力に書く。

フロントエンドの型とクライアントはこの文書から生成するので、`apps/frontend/openapi.json` として
リポジトリに置く。API と食い違うとテストが落ちる。
"""

import asyncio
import json

from todo_takibiapi import api

if __name__ == "__main__":
    document = asyncio.run(api.request("/openapi.json")).json()
    print(json.dumps(document, ensure_ascii=False, indent=2))

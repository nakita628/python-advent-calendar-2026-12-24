"""フロントエンドの型とクライアントの元になる文書が、API の実際の契約と一致しているか。"""

import json
from pathlib import Path

import pytest

from todo_takibiapi import api, app

DOCUMENT = Path(__file__).parent.parent / "apps/frontend/openapi.json"


@pytest.mark.anyio
async def test_document_of_the_frontend_is_up_to_date() -> None:
    assert (await api.request("/openapi.json")).json() == json.loads(DOCUMENT.read_text()), (
        "apps/frontend/openapi.json が API とずれています。`pnpm openapi` で作り直してください"
    )


@pytest.mark.anyio
async def test_swagger_ui_reads_the_document() -> None:
    page = await app.request("/api/ui")
    assert page.status == 200
    assert page.headers["content-type"] == "text/html; charset=utf-8"
    assert 'url: "/api/openapi.json"' in page.text()
    assert (await app.request("/api/openapi.json")).status == 200

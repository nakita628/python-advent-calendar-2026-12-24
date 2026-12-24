"""フロントエンドの型とクライアントの元になる文書が、API の実際の契約と一致しているか。"""

import json
from pathlib import Path

import pytest

from todo_takibiapi import api

DOCUMENT = Path(__file__).parent.parent / "apps/frontend/openapi.json"


@pytest.mark.anyio
async def test_document_of_the_frontend_is_up_to_date() -> None:
    assert (await api.request("/openapi.json")).json() == json.loads(DOCUMENT.read_text()), (
        "apps/frontend/openapi.json が API とずれています。`pnpm openapi` で作り直してください"
    )

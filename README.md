# python-advent-calendar-2026-12-24

画面（React）と API（Python）からなる Todo アプリ。1 つのサーバーが、1 つのポートで両方を配信する。
画面が API を呼ぶコードは、API が書き出す OpenAPI 文書からすべて生成する。

![Todo を追加し、完了にし、詳細を開き、削除するところ](demo.gif)

| ディレクトリ | 内容 |
| --- | --- |
| `apps/todo-takibiapi` | [TakibiAPI](https://github.com/nakita628/takibiapi) と zopy の API。ビルドした画面も配信する |
| `apps/frontend` | 画面。React、[TanStack Query](https://tanstack.com/query/latest)、[formisch](https://formisch.dev/)、[StyleX](https://stylexjs.com/) |
| `tests` | API のテスト |

## Getting started

```sh
uv sync
pnpm install
pnpm db                          # todo.db にテーブルを作る
pnpm build                       # 画面を apps/frontend/dist にビルド
uv run python -m todo_takibiapi  # http://127.0.0.1:8000 で画面と API を配信
```

API は http://127.0.0.1:8000/api/ui の Swagger UI（[takibi-swagger-ui](https://github.com/nakita628/takibiapi/tree/main/packages/takibi-swagger-ui)）から試せる。

![Swagger UI から Todo を作成し、一覧を取得するところ](swagger.gif)

画面を書きかえながら動かすときは、API と Vite を並べて起動する。`/api` は Vite が API に中継する。

```sh
uv run python -m todo_takibiapi
pnpm dev  # http://localhost:5173
```

設定は環境変数 `HOST`、`PORT`、`DATABASE_URL`、`STATIC_DIR`（画面の場所）で渡す。
DB は、指定がなければ SQLite の `todo.db`。

## 生成するもの

テーブルは `schema.prisma` に、API の契約は `routes/` に書く。残りはそこから生成する。
`todo.db` のほかは、生成したものもコミットする。

```
schema.prisma ┬ prisma ───→ todo.db のテーブル
              └ hekireki ─→ db/models.py（SQLAlchemy モデル）、ER.png

routes/ ─→ openapi.json ─ hono-takibi ─→ src/api/app.ts      API の型
                                         src/lib/client.ts   その型で動く Hono RPC クライアント
                                         src/hooks/index.ts  1 操作につき 1 つの TanStack Query フック
```

```sh
pnpm db && pnpm hekireki  # schema.prisma を変えたとき
pnpm openapi              # routes/ を変えたとき
```

`routes/` を変えて `pnpm openapi` を忘れるとテストが落ちる。画面が古い契約に頼っていれば、型検査が落ちる。

## 構成

API は、[zod-openapi-hono-todo](https://github.com/nakita628/zod-openapi-hono-todo) と同じ層に分ける。

```
handlers → usecases → services → infra → db
```

| 層 | 役割 |
| --- | --- |
| `routes` | 契約。スキーマと操作だけを、hono-takibi が生成する `routes` と同じ形で 1 ファイルに書く |
| `handlers` | HTTP とユースケースの橋渡し。返す JSON は、それぞれのハンドラに書く |
| `usecases` | 1 操作につき 1 関数。失敗は例外ではなく [returns](https://returns.readthedocs.io/) の `Result` で返す |
| `services` | 1 関数につき 1 つの SQL（[SQLAlchemy](https://www.sqlalchemy.org/)） |
| `infra` / `db` | DB への接続（プロセスに 1 つだけの `db`）と、生成したモデル、ブランド型（`TodoId` / `TodoTitle`） |
| `errors` / `constants` | 起こりうる失敗と、固定値 |

`usecases` と `services` の入力は、それぞれの層が関数のすぐ上に `XxxInput`（`TypedDict`）で定義する。呼ぶ側は dict を渡すだけで、
上の層のスキーマを下の層が知ることはない。

`__init__.py` は参考リポジトリの `index.ts` に当たる。各層のものは中身をまとめて公開し、ほかの層はそこから import する。
いちばん上の `todo_takibiapi/__init__.py` がアプリを組み立て、検証エラーや 404、500 の応答もここに書く。

層をまたぐ import は [import-linter](https://import-linter.readthedocs.io/) が止める（`pyproject.toml`）。

## チェック

```sh
uv run ruff check . && uv run ruff format --check .
uv run pyright
uv run lint-imports
uv run pytest
pnpm check  # 画面の整形、lint、型検査
pnpm e2e    # Playwright
```

`pnpm e2e` の前に、1 度だけ `pnpm --filter frontend exec playwright install chromium` を実行する。

## Bazel

```sh
bazel test //...                     # pytest、画面の型検査、生成したものが古くないか
bazel run //apps/todo-takibiapi      # 画面をビルドし、8000 で画面と API を配信
bazel run //apps/frontend:generated  # `pnpm openapi` と同じ
```

`bazel run` でアプリを動かす前に、1 度だけ `pnpm db` を実行する。

依存は `uv.lock` と `pnpm-lock.yaml` からそのまま読む。マシンごとの設定は `user.bazelrc` に書く（git には入れない）。

![ER](./ER.png)

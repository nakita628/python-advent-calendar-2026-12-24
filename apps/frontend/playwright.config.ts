import { defineConfig } from '@playwright/test'

// 本番と同じく、画面と API を 1 つのポートで配信するサーバーに対して走らせる。ポートは
// `python -m todo_takibiapi` のもの（8000）と重ならない。DB は空のものを用意する。
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  reporter: 'list',
  use: { baseURL: 'http://127.0.0.1:8100', trace: 'retain-on-failure' },
  webServer: {
    command:
      'DB="$(mktemp -d)/todo.db" && pnpm exec prisma db push --url "file:$DB" && ' +
      'DATABASE_URL="sqlite+aiosqlite:///$DB" exec uv run python -m todo_takibiapi',
    cwd: '../..',
    env: { PORT: '8100' },
    url: 'http://127.0.0.1:8100/api/todos',
  },
})

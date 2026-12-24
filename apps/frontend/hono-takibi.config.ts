import { defineConfig } from 'hono-takibi'

// API は Python にある。Python が書き出した openapi.json から、呼ぶ側のコードだけを生成する。
//
//   src/api/app.ts      API の型（実行されるコードはない）
//   src/lib/client.ts   その型で動く Hono RPC クライアント
//   src/hooks/index.ts  1 操作につき 1 つの TanStack Query フック
//
// `client` には `output`（ルート）と `template`（ハンドラの雛形）の指定が要るが、サーバーを書かない
// ここでは使い道がないので、キャッシュに捨てる。クライアントは `import` で型のほうを見る。
export default defineConfig({
  input: 'openapi.json',
  type: { output: 'src/api/app.ts', readonly: true },
  client: { output: 'src/lib/client.ts', baseUrl: '/api', import: '@/api' },
  'tanstack-query': { output: 'src/hooks/index.ts' },
  output: 'node_modules/.cache/hono-takibi/routes.ts',
  template: { routeHandler: true },
  format: { printWidth: 100, singleQuote: true, semi: false },
})

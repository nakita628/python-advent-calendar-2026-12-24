import { fileURLToPath } from 'node:url'

import stylex from '@stylexjs/unplugin'
import { tanstackRouter } from '@tanstack/router-plugin/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite-plus'
import type { OxfmtConfig } from 'vite-plus/fmt'
import type { OxlintConfig } from 'vite-plus/lint'

// 生成されるもの。openapi.json は Python、ルートの一覧は TanStack Router、残りは hono-takibi が書く。
const generated = [
  '**/dist/**',
  '**/*.gen.ts',
  'openapi.json',
  'src/api/app.ts',
  'src/hooks/index.ts',
  'src/lib/**',
  'test-results/**',
]

const lint: OxlintConfig = {
  plugins: ['eslint', 'typescript', 'unicorn', 'oxc', 'import', 'react', 'jsx-a11y'],
  categories: { correctness: 'error', suspicious: 'error', perf: 'error' },
  ignorePatterns: generated,
  jsPlugins: ['@stylexjs/eslint-plugin'],
  rules: {
    'react/react-in-jsx-scope': 'off', // JSX の変換が自動で読み込む
    'import/no-unassigned-import': 'off', // `import './style.css'`
    'import/no-named-as-default': 'off', // react-hot-toast
    'import/no-named-as-default-member': 'off', // `stylex.vite()`

    'no-console': 'error',
    eqeqeq: 'error',
    'typescript/consistent-type-imports': 'error',
    'typescript/no-explicit-any': 'error',
    'typescript/no-non-null-assertion': 'error',
    'react/rules-of-hooks': 'error',
    'react/button-has-type': 'error',
    'unicorn/prefer-node-protocol': 'error',
    'import/no-cycle': 'error',

    '@stylexjs/valid-styles': 'error',
    '@stylexjs/valid-shorthands': 'error',
    '@stylexjs/no-unused': 'error',
    '@stylexjs/no-conflicting-props': 'error',
    '@stylexjs/no-legacy-contextual-styles': 'error',
    '@stylexjs/no-lookahead-selectors': 'error',
    '@stylexjs/no-nonstandard-styles': 'error',
    '@stylexjs/enforce-extension': ['error', { themeFileExtension: '.stylex.ts' }],
    '@stylexjs/sort-keys': 'error',
  },
  options: { typeAware: true, typeCheck: true, reportUnusedDisableDirectives: 'error' },
}

const fmt: OxfmtConfig = {
  ignorePatterns: generated,
  printWidth: 100,
  singleQuote: true,
  semi: false,
  sortPackageJson: true,
  sortImports: {},
}

export default defineConfig(({ mode }) => ({
  plugins: [
    tanstackRouter({ target: 'react', autoCodeSplitting: true }),
    // StyleX は React のプラグインより先に、変換前のソースを読む。集めた CSS は src/style.css に足す。
    stylex.vite({
      dev: mode === 'development',
      // StyleX の規則をカスケードレイヤーに入れ、src/style.css の `reset` をその前に並べる。
      useCSSLayers: { before: ['reset'] },
      lightningcssOptions: { minify: mode === 'production' },
      aliases: { '@/*': [fileURLToPath(new URL('src/*', import.meta.url))] },
      unstable_moduleResolution: { type: 'commonJS', rootDir: import.meta.dirname },
    }),
    react(),
  ],
  resolve: { tsconfigPaths: true },
  server: {
    // 本番と同じく、画面と API を 1 つのオリジンに見せる。
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
  lint,
  fmt,
}))

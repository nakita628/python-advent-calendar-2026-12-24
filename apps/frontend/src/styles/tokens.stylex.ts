import * as stylex from '@stylexjs/stylex'

/** 色。文字は背景に対して 4.5:1 以上、入力欄の枠は 3:1 以上のコントラストを保つ（WCAG 2.2 AA）。 */
export const colors = stylex.defineVars({
  pageTop: '#f8fafc',
  pageBottom: '#eef2ff',
  card: '#ffffff',
  cardEdge: 'rgb(15 23 42 / 0.06)',
  /** 区切り線と、進み具合の余白 */
  line: '#e2e8f0',
  /** 入力欄の枠 */
  control: '#7587a1',
  text: '#0f172a',
  textMuted: '#475569',
  /** 完了した Todo と、入力欄の例 */
  textDim: '#64748b',
  primary: '#4f46e5',
  primaryHover: '#4338ca',
  primarySoft: '#c7d2fe',
  onPrimary: '#ffffff',
  danger: '#be123c',
  dangerSoft: '#fff1f2',
  done: '#047857',
  doneSoft: '#ecfdf5',
  open: '#b45309',
  openSoft: '#fffbeb',
})

export const space = stylex.defineConsts({
  xs: '4px',
  sm: '8px',
  md: '12px',
  lg: '16px',
  xl: '24px',
  xxl: '32px',
  xxxl: '48px',
})

export const radius = stylex.defineConsts({
  md: '8px',
  lg: '12px',
  xl: '16px',
  full: '9999px',
})

export const font = stylex.defineConsts({
  sans: "system-ui, -apple-system, 'Segoe UI', 'Hiragino Sans', 'Noto Sans JP', sans-serif",
  mono: 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
  xs: '0.75rem',
  sm: '0.875rem',
  md: '1rem',
  lg: '1.125rem',
  xl: '1.5rem',
  xxl: '1.875rem',
})

export const media = stylex.defineConsts({
  wide: '@media (min-width: 640px)',
})

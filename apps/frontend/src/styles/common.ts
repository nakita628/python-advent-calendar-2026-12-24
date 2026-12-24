import * as stylex from '@stylexjs/stylex'

import { colors, media, radius, space } from '@/styles/tokens.stylex'

/** 一覧と詳細で同じ見た目にするもの。 */
export const common = stylex.create({
  card: {
    padding: { default: space.xl, [media.wide]: space.xxl },
    borderRadius: radius.xl,
    backgroundColor: colors.card,
    boxShadow: `0 1px 2px ${colors.cardEdge}, 0 0 0 1px ${colors.cardEdge}`,
  },
  /** 完了した Todo のタイトル */
  done: {
    color: colors.textDim,
    textDecorationLine: 'line-through',
  },
})

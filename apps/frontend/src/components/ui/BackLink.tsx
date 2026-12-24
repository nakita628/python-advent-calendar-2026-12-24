import * as stylex from '@stylexjs/stylex'
import { Link } from '@tanstack/react-router'

import { colors, font } from '@/styles/tokens.stylex'

const styles = stylex.create({
  link: {
    color: { default: colors.textMuted, ':hover': colors.primary },
    fontSize: font.sm,
    fontWeight: 500,
    textDecorationLine: 'none',
  },
})

export function BackLink() {
  return (
    <Link to="/" {...stylex.props(styles.link)}>
      ← 一覧に戻る
    </Link>
  )
}

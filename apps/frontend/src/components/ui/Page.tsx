import * as stylex from '@stylexjs/stylex'
import type { ReactNode } from 'react'

import { space } from '@/styles/tokens.stylex'

const styles = stylex.create({
  page: {
    marginInline: 'auto',
    paddingBlock: space.xxxl,
    paddingInline: space.lg,
    maxWidth: 576,
  },
})

/** 画面の中央に置く 1 列。 */
export function Page({ children }: { readonly children: ReactNode }) {
  return <main {...stylex.props(styles.page)}>{children}</main>
}

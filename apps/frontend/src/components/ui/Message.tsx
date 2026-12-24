import * as stylex from '@stylexjs/stylex'
import type { ReactNode } from 'react'

import { BackLink } from '@/components/ui/BackLink'
import { Page } from '@/components/ui/Page'
import { colors, font, space } from '@/styles/tokens.stylex'

const styles = stylex.create({
  message: {
    gap: space.sm,
    paddingBlock: space.lg,
    alignItems: 'center',
    display: 'flex',
    flexDirection: 'column',
    textAlign: 'center',
  },
  title: {
    color: colors.text,
    fontSize: font.lg,
    fontWeight: 600,
  },
  text: {
    color: colors.textMuted,
    fontSize: font.sm,
  },
  actions: {
    marginBlockStart: space.lg,
  },
})

/** 中身のかわりに見せる 1 枚。読み込み中、失敗、見つからない。 */
export function Message({
  title,
  text,
  back = false,
  children,
}: {
  readonly title: string
  readonly text?: string
  /** 一覧へのリンクを付ける */
  readonly back?: boolean
  readonly children?: ReactNode
}) {
  return (
    <Page>
      <div {...stylex.props(styles.message)}>
        <h1 {...stylex.props(styles.title)}>{title}</h1>
        {text !== undefined && <p {...stylex.props(styles.text)}>{text}</p>}
        <div {...stylex.props(styles.actions)}>
          {children}
          {back && <BackLink />}
        </div>
      </div>
    </Page>
  )
}

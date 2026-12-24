import * as stylex from '@stylexjs/stylex'

import { Page } from '@/components/ui/Page'
import { CreateTodoForm } from '@/features/todos/components/CreateTodoForm'
import { TodoItem } from '@/features/todos/components/TodoItem'
import { useSuspenseTodos } from '@/hooks'
import { common } from '@/styles/common'
import { colors, font, radius, space } from '@/styles/tokens.stylex'

const styles = stylex.create({
  header: {
    marginBlockEnd: space.xxl,
  },
  title: {
    color: colors.text,
    fontSize: font.xxl,
    fontWeight: 700,
    letterSpacing: '-0.025em',
  },
  lead: {
    color: colors.textMuted,
    fontSize: font.sm,
    marginBlockStart: space.xs,
  },
  empty: {
    gap: space.xs,
    paddingBlock: space.xxxl,
    alignItems: 'center',
    color: colors.textMuted,
    display: 'flex',
    flexDirection: 'column',
    fontSize: font.sm,
    textAlign: 'center',
  },
  sparkles: {
    fontSize: '2.25rem',
  },
  emptyTitle: {
    fontSize: font.md,
    fontWeight: 500,
  },
  list: {
    marginBlockStart: space.lg,
  },
  footer: {
    gap: space.lg,
    alignItems: 'center',
    color: colors.textMuted,
    display: 'flex',
    fontSize: font.sm,
    justifyContent: 'space-between',
    marginBlockStart: space.xl,
  },
  track: {
    borderRadius: radius.full,
    overflow: 'hidden',
    backgroundColor: colors.line,
    height: 6,
    width: 128,
  },
  bar: (percent: string) => ({
    borderRadius: radius.full,
    backgroundColor: colors.primary,
    transitionDuration: '300ms',
    transitionProperty: 'width',
    height: '100%',
    width: percent,
  }),
})

export function TodoApp() {
  const { data: todos } = useSuspenseTodos()
  const remaining = todos.filter((todo) => !todo.completed).length
  const done = todos.length - remaining

  return (
    <Page>
      <header {...stylex.props(styles.header)}>
        <h1 {...stylex.props(styles.title)}>Todo</h1>
        <p {...stylex.props(styles.lead)}>ひとつずつ、片付けていく。</p>
      </header>

      <div {...stylex.props(common.card)}>
        <CreateTodoForm />

        {todos.length === 0 ? (
          <div {...stylex.props(styles.empty)}>
            <p aria-hidden="true" {...stylex.props(styles.sparkles)}>
              ✨
            </p>
            <p {...stylex.props(styles.emptyTitle)}>まだ Todo がありません</p>
            <p>上のフォームから最初の 1 件を追加してください</p>
          </div>
        ) : (
          <>
            <ul {...stylex.props(styles.list)}>
              {todos.map((todo) => (
                <TodoItem key={todo.id} todo={todo} />
              ))}
            </ul>

            <footer {...stylex.props(styles.footer)}>
              <span>
                残り {remaining} 件 / 全 {todos.length} 件
              </span>
              <div aria-hidden="true" {...stylex.props(styles.track)}>
                <div {...stylex.props(styles.bar(`${(done / todos.length) * 100}%`))} />
              </div>
            </footer>
          </>
        )}
      </div>
    </Page>
  )
}

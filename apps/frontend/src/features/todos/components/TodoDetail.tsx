import * as stylex from '@stylexjs/stylex'
import { useQueryClient } from '@tanstack/react-query'
import { useNavigate } from '@tanstack/react-router'
import toast from 'react-hot-toast'

import { BackLink } from '@/components/ui/BackLink'
import { Button } from '@/components/ui/Button'
import { Page } from '@/components/ui/Page'
import {
  getTodosQueryKey,
  getTodosTodoIdQueryKey,
  useDeleteTodosTodoId,
  usePatchTodosTodoId,
  useSuspenseTodosTodoId,
} from '@/hooks'
import { common } from '@/styles/common'
import { colors, font, media, radius, space } from '@/styles/tokens.stylex'

const styles = stylex.create({
  article: {
    marginBlockStart: space.lg,
  },
  heading: {
    gap: space.lg,
    alignItems: 'flex-start',
    display: 'flex',
    justifyContent: 'space-between',
  },
  title: {
    color: colors.text,
    fontSize: font.xl,
    fontWeight: 700,
    letterSpacing: '-0.025em',
    lineHeight: 1.35,
    overflowWrap: 'anywhere',
  },
  badge: {
    borderRadius: radius.full,
    paddingBlock: '2px',
    paddingInline: '10px',
    boxShadow: 'inset 0 0 0 1px currentColor',
    flexShrink: 0,
    fontSize: font.xs,
    fontWeight: 500,
    marginBlockStart: '6px',
  },
  badgeDone: { backgroundColor: colors.doneSoft, color: colors.done },
  badgeOpen: { backgroundColor: colors.openSoft, color: colors.open },
  facts: {
    gap: space.lg,
    display: 'grid',
    fontSize: font.sm,
    gridTemplateColumns: { default: '1fr', [media.wide]: '1fr 1fr' },
    marginBlockStart: space.xxl,
  },
  id: {
    gridColumn: { default: null, [media.wide]: '1 / -1' },
  },
  term: {
    color: colors.textMuted,
  },
  fact: {
    color: colors.text,
    fontWeight: 500,
    marginBlockStart: space.xs,
  },
  mono: {
    fontFamily: font.mono,
    fontSize: font.xs,
    fontWeight: 400,
  },
  actions: {
    gap: space.sm,
    borderBlockStartColor: colors.line,
    borderBlockStartStyle: 'solid',
    borderBlockStartWidth: 1,
    display: 'flex',
    marginBlockStart: space.xxl,
    paddingBlockStart: space.xl,
  },
})

const formatDateTime = (iso: string) =>
  new Date(iso).toLocaleString('ja-JP', { dateStyle: 'medium', timeStyle: 'short' })

export function TodoDetail({ todoId }: { readonly todoId: string }) {
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  const { data: todo } = useSuspenseTodosTodoId({ param: { todoId } })
  // 開いていない一覧も取り直す（`all`）。そうしないと、戻ったときに変更前の一覧が見える。
  const patch = usePatchTodosTodoId({
    mutation: {
      onSuccess: (updated) =>
        queryClient.setQueryData(getTodosTodoIdQueryKey({ param: { todoId } }), updated),
      onError: () => toast.error('更新に失敗しました'),
      onSettled: () =>
        queryClient.invalidateQueries({ queryKey: getTodosQueryKey(), refetchType: 'all' }),
    },
  })
  const del = useDeleteTodosTodoId({
    mutation: {
      onError: () => toast.error('削除に失敗しました'),
      onSettled: () =>
        queryClient.invalidateQueries({ queryKey: getTodosQueryKey(), refetchType: 'all' }),
    },
  })
  // 応答を待つあいだは、送った値を見せる。
  const completed = (patch.isPending ? patch.variables.json.completed : null) ?? todo.completed

  return (
    <Page>
      <BackLink />

      <article {...stylex.props(common.card, styles.article)}>
        <div {...stylex.props(styles.heading)}>
          <h1 {...stylex.props(styles.title, completed && common.done)}>{todo.title}</h1>
          <span {...stylex.props(styles.badge, completed ? styles.badgeDone : styles.badgeOpen)}>
            {completed ? '完了' : '未完了'}
          </span>
        </div>

        <dl {...stylex.props(styles.facts)}>
          <div>
            <dt {...stylex.props(styles.term)}>作成日時</dt>
            <dd {...stylex.props(styles.fact)}>{formatDateTime(todo.createdAt)}</dd>
          </div>
          <div>
            <dt {...stylex.props(styles.term)}>更新日時</dt>
            <dd {...stylex.props(styles.fact)}>{formatDateTime(todo.updatedAt)}</dd>
          </div>
          <div {...stylex.props(styles.id)}>
            <dt {...stylex.props(styles.term)}>ID</dt>
            <dd {...stylex.props(styles.fact, styles.mono)}>{todo.id}</dd>
          </div>
        </dl>

        <div {...stylex.props(styles.actions)}>
          <Button
            onClick={() => patch.mutate({ param: { todoId }, json: { completed: !completed } })}
          >
            {completed ? '未完了にする' : '完了にする'}
          </Button>
          <Button
            variant="danger"
            onClick={() =>
              del.mutate(
                { param: { todoId } },
                // 履歴も置き換える。「戻る」で、消した Todo の画面には戻らない。
                { onSuccess: () => void navigate({ to: '/', replace: true }) },
              )
            }
            disabled={del.isPending}
          >
            削除
          </Button>
        </div>
      </article>
    </Page>
  )
}

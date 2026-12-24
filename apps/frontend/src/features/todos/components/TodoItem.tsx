import * as stylex from '@stylexjs/stylex'
import { useQueryClient } from '@tanstack/react-query'
import { Link } from '@tanstack/react-router'
import type { InferResponseType } from 'hono/client'
import toast from 'react-hot-toast'

import { Button } from '@/components/ui/Button'
import {
  getTodosQueryKey,
  getTodosTodoIdQueryKey,
  useDeleteTodosTodoId,
  usePatchTodosTodoId,
} from '@/hooks'
import type { client } from '@/lib'
import { common } from '@/styles/common'
import { colors, space } from '@/styles/tokens.stylex'

type Todo = InferResponseType<typeof client.todos.$get, 200>[number]

const styles = stylex.create({
  item: {
    gap: space.md,
    paddingBlock: space.md,
    alignItems: 'center',
    borderBlockStartColor: colors.line,
    borderBlockStartStyle: { default: 'solid', ':first-child': 'none' },
    borderBlockStartWidth: 1,
    display: 'flex',
  },
  checkbox: {
    margin: 0,
    accentColor: colors.primary,
    cursor: 'pointer',
    flexShrink: 0,
    height: 20,
    width: 20,
  },
  link: {
    overflow: 'hidden',
    color: { default: colors.text, ':hover': colors.primary },
    flexGrow: 1,
    textDecorationLine: 'none',
    textOverflow: 'ellipsis',
    whiteSpace: 'nowrap',
    minWidth: 0,
  },
})

export function TodoItem({ todo }: { readonly todo: Todo }) {
  const queryClient = useQueryClient()
  const patch = usePatchTodosTodoId({
    mutation: {
      onSuccess: (updated) =>
        queryClient.setQueryData(getTodosTodoIdQueryKey({ param: { todoId: todo.id } }), updated),
      onError: () => toast.error('更新に失敗しました'),
      onSettled: () => queryClient.invalidateQueries({ queryKey: getTodosQueryKey() }),
    },
  })
  const del = useDeleteTodosTodoId({
    mutation: {
      onError: () => toast.error('削除に失敗しました'),
      onSettled: () => queryClient.invalidateQueries({ queryKey: getTodosQueryKey() }),
    },
  })
  // 応答を待つあいだは、送った値を見せる。
  const completed = (patch.isPending ? patch.variables.json.completed : null) ?? todo.completed

  return (
    <li {...stylex.props(styles.item)}>
      <input
        type="checkbox"
        checked={completed}
        onChange={() =>
          patch.mutate({ param: { todoId: todo.id }, json: { completed: !completed } })
        }
        aria-label={`「${todo.title}」を${completed ? '未完了' : '完了'}にする`}
        {...stylex.props(styles.checkbox)}
      />
      <Link
        to="/todos/$todoId"
        params={{ todoId: todo.id }}
        {...stylex.props(styles.link, completed && common.done)}
      >
        {todo.title}
      </Link>
      <Button
        variant="danger"
        size="sm"
        onClick={() => del.mutate({ param: { todoId: todo.id } })}
        disabled={del.isPending}
        aria-label={`「${todo.title}」を削除`}
      >
        削除
      </Button>
    </li>
  )
}

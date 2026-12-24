import { createFileRoute } from '@tanstack/react-router'
import { DetailedError } from 'hono/client'

import { LoadError } from '@/components/LoadError'
import { Message } from '@/components/ui/Message'
import { TodoDetail } from '@/features/todos/components/TodoDetail'
import { getTodosTodoIdQueryOptions } from '@/hooks'

export const Route = createFileRoute('/todos/$todoId')({
  loader: ({ context, params }) =>
    context.queryClient.ensureQueryData(getTodosTodoIdQueryOptions({ param: params })),
  // 404 は消された Todo、422 は ID の形をしていない URL。どちらも開き直しても見つからない。
  errorComponent: ({ error }) =>
    error instanceof DetailedError && (error.statusCode === 404 || error.statusCode === 422) ? (
      <Message
        title="Todo が見つかりません"
        text="削除されたか、URL が間違っている可能性があります"
        back
      />
    ) : (
      <LoadError />
    ),
  component: RouteComponent,
})

function RouteComponent() {
  const { todoId } = Route.useParams()
  return <TodoDetail todoId={todoId} />
}

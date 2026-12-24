import { createFileRoute } from '@tanstack/react-router'

import { TodoApp } from '@/features/todos/components/TodoApp'
import { getTodosQueryOptions } from '@/hooks'

export const Route = createFileRoute('/')({
  loader: ({ context }) => context.queryClient.ensureQueryData(getTodosQueryOptions()),
  component: TodoApp,
})

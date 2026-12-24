import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'
import { createRouter, RouterProvider } from '@tanstack/react-router'
import { DetailedError } from 'hono/client'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { Toaster } from 'react-hot-toast'

import { LoadError } from '@/components/LoadError'
import { Message } from '@/components/ui/Message'
import { routeTree } from '@/routeTree.gen'

import './style.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // 4xx（見つからない、形式が違う）は何度聞いても同じ答えなので、聞き直さない。
      retry: (failureCount, error) =>
        failureCount < 3 && !(error instanceof DetailedError && error.statusCode < 500),
    },
  },
})

const router = createRouter({
  routeTree,
  context: { queryClient },
  defaultPendingComponent: () => <Message title="読み込み中…" />,
  defaultErrorComponent: LoadError,
  defaultNotFoundComponent: () => <Message title="ページが見つかりません" back />,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

const rootElement = document.getElementById('root')
if (!rootElement) {
  throw new Error('Root element not found')
}

createRoot(rootElement).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
      <Toaster />
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  </StrictMode>,
)

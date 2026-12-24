import * as stylex from '@stylexjs/stylex'
import type { QueryClient } from '@tanstack/react-query'
import { createRootRouteWithContext, Outlet } from '@tanstack/react-router'
import { TanStackRouterDevtools } from '@tanstack/react-router-devtools'

import { colors, font } from '@/styles/tokens.stylex'

const styles = stylex.create({
  background: {
    backgroundAttachment: 'fixed',
    backgroundImage: `linear-gradient(${colors.pageTop}, ${colors.pageBottom})`,
    color: colors.text,
    fontFamily: font.sans,
    lineHeight: 1.5,
    minHeight: '100dvh',
  },
})

export const Route = createRootRouteWithContext<{ queryClient: QueryClient }>()({
  component: () => (
    <div {...stylex.props(styles.background)}>
      <Outlet />
      <TanStackRouterDevtools />
    </div>
  ),
})

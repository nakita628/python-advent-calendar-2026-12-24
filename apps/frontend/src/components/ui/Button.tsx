import * as stylex from '@stylexjs/stylex'
import type { ComponentProps } from 'react'

import { colors, font, radius, space } from '@/styles/tokens.stylex'

const styles = stylex.create({
  base: {
    borderRadius: radius.md,
    borderStyle: 'none',
    cursor: { default: 'pointer', ':disabled': 'not-allowed' },
    flexShrink: 0,
    fontWeight: 600,
    opacity: { default: 1, ':disabled': 0.5 },
    transitionDuration: '150ms',
    transitionProperty: 'background-color',
  },
})

const variants = stylex.create({
  primary: {
    backgroundColor: { default: colors.primary, ':hover': colors.primaryHover },
    color: colors.onPrimary,
  },
  danger: {
    backgroundColor: { default: 'transparent', ':hover': colors.dangerSoft },
    color: colors.danger,
  },
})

const sizes = stylex.create({
  sm: {
    paddingBlock: '6px',
    paddingInline: space.md,
    fontSize: font.sm,
  },
  md: {
    paddingBlock: space.sm,
    paddingInline: space.lg,
  },
})

export function Button({
  variant = 'primary',
  size = 'md',
  ...props
}: Omit<ComponentProps<'button'>, 'className' | 'style'> & {
  readonly variant?: keyof typeof variants
  readonly size?: keyof typeof sizes
}) {
  return (
    <button
      type="button"
      {...props}
      {...stylex.props(styles.base, variants[variant], sizes[size])}
    />
  )
}

import type { SubmitHandler } from '@formisch/react'
import { Field, Form, reset, setErrors, useForm } from '@formisch/react'
import * as stylex from '@stylexjs/stylex'
import { useQueryClient } from '@tanstack/react-query'
import type { InferResponseType } from 'hono/client'
import { DetailedError } from 'hono/client'
import toast from 'react-hot-toast'
import * as v from 'valibot'

import { Button } from '@/components/ui/Button'
import { getTodosQueryKey, usePostTodos } from '@/hooks'
import type { client } from '@/lib'
import { colors, font, radius, space } from '@/styles/tokens.stylex'

// 送る前に確かめるための、API と同じ規則。食い違っても、最後に決めるのは API（下の 422）。
const CreateTodoSchema = v.object({
  title: v.pipe(
    v.string(),
    v.trim(),
    v.nonEmpty('タイトルは必須です'),
    v.maxCodePoints(200, 'タイトルは 200 文字以内で入力してください'),
  ),
})

const styles = stylex.create({
  row: {
    gap: space.sm,
    display: 'flex',
  },
  input: {
    borderColor: { default: colors.control, ':focus': colors.primary },
    borderRadius: radius.lg,
    borderStyle: 'solid',
    borderWidth: 1,
    paddingBlock: '10px',
    paddingInline: space.lg,
    backgroundColor: { default: colors.pageTop, ':focus': colors.card },
    boxShadow: { default: 'none', ':focus': `0 0 0 3px ${colors.primarySoft}` },
    color: colors.text,
    flexGrow: 1,
    outlineStyle: 'none',
    minWidth: 0,
    '::placeholder': { color: colors.textDim },
  },
  invalid: {
    borderColor: colors.danger,
  },
  error: {
    color: colors.danger,
    fontSize: font.sm,
    marginBlockStart: space.sm,
  },
})

export function CreateTodoForm() {
  const queryClient = useQueryClient()
  const create = usePostTodos({
    mutation: {
      onSuccess: () => queryClient.invalidateQueries({ queryKey: getTodosQueryKey() }),
    },
  })
  const form = useForm({ schema: CreateTodoSchema })

  const submit: SubmitHandler<typeof CreateTodoSchema> = async (json) => {
    try {
      await create.mutateAsync({ json })
      reset(form)
    } catch (error) {
      const problem: InferResponseType<typeof client.todos.$post, 422> | null =
        error instanceof DetailedError && error.statusCode === 422 ? error.detail?.data : null
      const invalid = problem?.errors.find(({ field }) => field === 'title')
      if (invalid) {
        setErrors(form, { path: ['title'], errors: [invalid.message] })
      } else {
        toast.error('追加に失敗しました')
      }
    }
  }

  return (
    <Form of={form} onSubmit={submit}>
      <Field of={form} path={['title']}>
        {(field) => (
          <>
            <div {...stylex.props(styles.row)}>
              <input
                {...field.props}
                value={field.input}
                type="text"
                placeholder="なにをする？"
                aria-label="タイトル"
                aria-invalid={field.errors !== null}
                aria-describedby="title-error"
                autoComplete="off"
                {...stylex.props(styles.input, field.errors !== null && styles.invalid)}
              />
              <Button type="submit" disabled={form.isSubmitting}>
                {form.isSubmitting ? '追加中…' : '追加'}
              </Button>
            </div>
            <p id="title-error" {...stylex.props(field.errors !== null && styles.error)}>
              {field.errors?.[0]}
            </p>
          </>
        )}
      </Field>
    </Form>
  )
}

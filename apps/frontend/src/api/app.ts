type DeepReadonly<T> = T extends (infer R)[]
  ? readonly DeepReadonly<R>[]
  : T extends object
    ? { readonly [K in keyof T]: DeepReadonly<T[K]> }
    : T
type Todo = { id: string; title: string; completed: boolean; createdAt: string; updatedAt: string }
type TodoList = Todo[]
type InternalServerProblem = {
  type: '/problems/internal-server-error'
  title: 'サーバー内部エラー'
  status: 500
  detail: string
  instance: string
}
type ServiceUnavailableProblem = {
  type: '/problems/service-unavailable'
  title: 'サービス利用不可'
  status: 503
  detail: string
  instance: string
}
type CreateTodoRequest = { title: string }
type FieldError = { field: string; message: string }
type ValidationProblem = {
  type: '/problems/validation-failed'
  title: '検証に失敗しました'
  status: 422
  detail: string
  instance: string
  errors: FieldError[]
}
type NotFoundProblem = {
  type: '/problems/not-found'
  title: '見つかりません'
  status: 404
  detail: string
  instance: string
}
type UpdateTodoRequest = { title?: string; completed?: boolean }
declare const routes: import('@hono/zod-openapi').OpenAPIHono<
  import('hono/types').Env,
  DeepReadonly<
    {
      '/todos': {
        $get:
          | { input: {}; output: TodoList; outputFormat: 'json'; status: 200 }
          | { input: {}; output: InternalServerProblem; outputFormat: 'json'; status: 500 }
          | { input: {}; output: ServiceUnavailableProblem; outputFormat: 'json'; status: 503 }
        $post:
          | { input: { json: CreateTodoRequest }; output: Todo; outputFormat: 'json'; status: 201 }
          | {
              input: { json: CreateTodoRequest }
              output: ValidationProblem
              outputFormat: 'json'
              status: 422
            }
          | {
              input: { json: CreateTodoRequest }
              output: InternalServerProblem
              outputFormat: 'json'
              status: 500
            }
          | {
              input: { json: CreateTodoRequest }
              output: ServiceUnavailableProblem
              outputFormat: 'json'
              status: 503
            }
      }
    } & {
      '/todos/:todoId': {
        $get:
          | {
              input: { param: { todoId: string } }
              output: Todo
              outputFormat: 'json'
              status: 200
            }
          | {
              input: { param: { todoId: string } }
              output: NotFoundProblem
              outputFormat: 'json'
              status: 404
            }
          | {
              input: { param: { todoId: string } }
              output: ValidationProblem
              outputFormat: 'json'
              status: 422
            }
          | {
              input: { param: { todoId: string } }
              output: InternalServerProblem
              outputFormat: 'json'
              status: 500
            }
          | {
              input: { param: { todoId: string } }
              output: ServiceUnavailableProblem
              outputFormat: 'json'
              status: 503
            }
        $patch:
          | {
              input: { param: { todoId: string } } & { json: UpdateTodoRequest }
              output: Todo
              outputFormat: 'json'
              status: 200
            }
          | {
              input: { param: { todoId: string } } & { json: UpdateTodoRequest }
              output: NotFoundProblem
              outputFormat: 'json'
              status: 404
            }
          | {
              input: { param: { todoId: string } } & { json: UpdateTodoRequest }
              output: ValidationProblem
              outputFormat: 'json'
              status: 422
            }
          | {
              input: { param: { todoId: string } } & { json: UpdateTodoRequest }
              output: InternalServerProblem
              outputFormat: 'json'
              status: 500
            }
          | {
              input: { param: { todoId: string } } & { json: UpdateTodoRequest }
              output: ServiceUnavailableProblem
              outputFormat: 'json'
              status: 503
            }
        $delete:
          | { input: { param: { todoId: string } }; output: {}; outputFormat: string; status: 204 }
          | {
              input: { param: { todoId: string } }
              output: NotFoundProblem
              outputFormat: 'json'
              status: 404
            }
          | {
              input: { param: { todoId: string } }
              output: ValidationProblem
              outputFormat: 'json'
              status: 422
            }
          | {
              input: { param: { todoId: string } }
              output: InternalServerProblem
              outputFormat: 'json'
              status: 500
            }
          | {
              input: { param: { todoId: string } }
              output: ServiceUnavailableProblem
              outputFormat: 'json'
              status: 503
            }
      }
    }
  >,
  '/'
>
export default routes

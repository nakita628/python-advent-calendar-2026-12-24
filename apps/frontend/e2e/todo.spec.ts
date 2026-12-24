import type { Page } from '@playwright/test'
import { expect, test } from '@playwright/test'

// DB は 1 つで、テストは並列に走る。ほかのテストの Todo が一覧に混ざるので、名前で見分ける。
const uniqueTitle = (prefix: string) => `${prefix} ${crypto.randomUUID().slice(0, 8)}`

const createTodo = async (page: Page, title: string) => {
  await page.getByPlaceholder('なにをする？').fill(title)
  await page.getByRole('button', { name: '追加' }).click()
  await expect(page.getByRole('link', { name: title })).toBeVisible()
}

test('作成した Todo は新しい順に並び、入力欄は空になる', async ({ page }) => {
  const [older, newer] = [uniqueTitle('買い物'), uniqueTitle('洗濯')]
  await page.goto('/')
  await createTodo(page, older)
  await expect(page.getByPlaceholder('なにをする？')).toHaveValue('')
  await createTodo(page, newer)

  await page.reload()
  await expect(page.getByRole('link', { name: older })).toBeVisible()
  const titles = await page.getByRole('listitem').getByRole('link').allTextContents()
  expect(titles.filter((title) => [older, newer].includes(title))).toEqual([newer, older])
})

test('空のタイトルは送信しない', async ({ page }) => {
  await page.goto('/')
  const requests: string[] = []
  page.on('request', (request) => requests.push(request.method()))

  await page.getByPlaceholder('なにをする？').fill('   ')
  await page.getByRole('button', { name: '追加' }).click()

  await expect(page.getByText('タイトルは必須です')).toBeVisible()
  await expect(page.getByPlaceholder('なにをする？')).toBeFocused()
  await expect(page.getByPlaceholder('なにをする？')).toHaveAttribute('aria-invalid', 'true')
  expect(requests).not.toContain('POST')

  // 直しはじめると、エラーは消える
  await page.getByPlaceholder('なにをする？').fill('a')
  await expect(page.getByText('タイトルは必須です')).toHaveCount(0)
})

test('長すぎるタイトルは送信しない（文字数は API と同じ数え方）', async ({ page }) => {
  await page.goto('/')

  await page.getByPlaceholder('なにをする？').fill('あ'.repeat(201))
  await page.getByRole('button', { name: '追加' }).click()
  await expect(page.getByText('タイトルは 200 文字以内で入力してください')).toBeVisible()

  const longest = uniqueTitle('') + '😀'.repeat(191)
  await createTodo(page, longest)
})

test('API が断ったタイトルは、入力欄に理由を出す', async ({ page }) => {
  await page.goto('/')
  await page.route('**/api/todos', (route) =>
    route.request().method() === 'POST'
      ? route.fulfill({
          status: 422,
          contentType: 'application/problem+json',
          json: {
            type: '/problems/validation-failed',
            title: '検証に失敗しました',
            status: 422,
            detail: 'リクエストの検証に失敗しました。',
            instance: '/api/todos',
            errors: [{ field: 'title', message: 'このタイトルは使えません' }],
          },
        })
      : route.continue(),
  )

  await page.getByPlaceholder('なにをする？').fill('買い物')
  await page.getByRole('button', { name: '追加' }).click()

  await expect(page.getByText('このタイトルは使えません')).toBeVisible()
  await expect(page.getByPlaceholder('なにをする？')).toHaveValue('買い物')
})

test('追加できなかったときは、失敗を知らせて入力を残す', async ({ page }) => {
  await page.goto('/')
  await page.route('**/api/todos', (route) =>
    route.request().method() === 'POST' ? route.abort() : route.continue(),
  )

  await page.getByPlaceholder('なにをする？').fill('買い物')
  await page.getByRole('button', { name: '追加' }).click()

  await expect(page.getByText('追加に失敗しました')).toBeVisible()
  await expect(page.getByPlaceholder('なにをする？')).toHaveValue('買い物')
})

test('詳細ページで完了状態を切り替えると、一覧にも反映される', async ({ page }) => {
  const title = uniqueTitle('詳細確認')
  await page.goto('/')
  await createTodo(page, title)

  await page.getByRole('link', { name: title }).click()

  await expect(page).toHaveURL(/\/todos\/[a-z0-9]+$/)
  await expect(page.getByRole('heading', { name: title })).toBeVisible()
  await expect(page.getByText('未完了', { exact: true })).toBeVisible()
  await expect(page.getByText('作成日時', { exact: true })).toBeVisible()
  await expect(page.getByText('更新日時', { exact: true })).toBeVisible()

  await page.getByRole('button', { name: '完了にする' }).click()
  await expect(page.getByText('完了', { exact: true })).toBeVisible()
  await expect(page.getByRole('button', { name: '未完了にする' })).toBeVisible()

  await page.getByRole('link', { name: '一覧に戻る' }).click()
  await expect(page).toHaveURL('/')
  await expect(
    page.getByRole('listitem').filter({ hasText: title }).getByRole('checkbox'),
  ).toBeChecked()
})

test('一覧で Todo を完了にして削除する', async ({ page }) => {
  const title = uniqueTitle('掃除')
  await page.goto('/')
  await createTodo(page, title)

  const item = page.getByRole('listitem').filter({ hasText: title })
  await item.getByRole('checkbox').click()
  await expect(item.getByRole('checkbox')).toBeChecked()
  await expect(item.getByRole('link')).toHaveCSS('text-decoration-line', 'line-through')

  await page.reload()
  await expect(item.getByRole('checkbox')).toBeChecked()

  await item.getByRole('button', { name: '削除' }).click()
  await expect(page.getByRole('link', { name: title })).toHaveCount(0)
})

test('詳細ページで削除すると一覧に戻り、「戻る」でも消えた Todo は開かない', async ({ page }) => {
  const title = uniqueTitle('不要')
  await page.goto('/')
  await createTodo(page, title)
  await page.getByRole('link', { name: title }).click()

  await page.getByRole('button', { name: '削除', exact: true }).click()

  await expect(page).toHaveURL('/')
  await expect(page.getByRole('heading', { name: 'Todo', exact: true })).toBeVisible()
  await expect(page.getByRole('link', { name: title })).toHaveCount(0)

  await page.goBack()
  await expect(page.getByRole('heading', { name: title })).toHaveCount(0)
})

test('ほかの画面で消された Todo を操作すると、失敗を知らせて一覧から消す', async ({
  page,
  request,
}) => {
  const title = uniqueTitle('先に消える')
  await page.goto('/')
  await createTodo(page, title)
  const path = await page.getByRole('link', { name: title }).getAttribute('href')
  expect((await request.delete(`/api${path}`)).status()).toBe(204)

  await page.getByRole('listitem').filter({ hasText: title }).getByRole('checkbox').click()

  await expect(page.getByText('更新に失敗しました')).toBeVisible()
  await expect(page.getByRole('link', { name: title })).toHaveCount(0)
})

for (const id of ['kx9a2b3c4d5e6f7g8h9i0j1k', 'NOT-AN-ID']) {
  test(`存在しない Todo: ${id}`, async ({ page }) => {
    await page.goto(`/todos/${id}`)

    await expect(page.getByRole('heading', { name: 'Todo が見つかりません' })).toBeVisible()
  })
}

test('存在しないページ', async ({ page }) => {
  await page.goto('/nothing')

  await expect(page.getByRole('heading', { name: 'ページが見つかりません' })).toBeVisible()
  await page.getByRole('link', { name: '一覧に戻る' }).click()
  await expect(page.getByRole('heading', { name: 'Todo', exact: true })).toBeVisible()
})

test('読み込みに失敗したら、もう一度読み込める', async ({ page }) => {
  await page.route('**/api/todos/*', (route) =>
    route.fulfill({ status: 400, contentType: 'application/json', json: {} }),
  )
  const title = uniqueTitle('読み直し')
  await page.goto('/')
  await createTodo(page, title)
  await page.getByRole('link', { name: title }).click()
  await expect(page.getByRole('heading', { name: '読み込みに失敗しました' })).toBeVisible()

  await page.unroute('**/api/todos/*')
  await page.getByRole('button', { name: 'もう一度読み込む' }).click()
  await expect(page.getByRole('heading', { name: title })).toBeVisible()
})

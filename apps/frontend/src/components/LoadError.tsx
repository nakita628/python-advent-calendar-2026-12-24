import { useRouter } from '@tanstack/react-router'

import { Button } from '@/components/ui/Button'
import { Message } from '@/components/ui/Message'

/** 画面のデータを読み込めなかったとき。 */
export function LoadError() {
  const router = useRouter()
  return (
    <Message title="読み込みに失敗しました" text="時間をおいて、もう一度お試しください。">
      <Button size="sm" onClick={() => void router.invalidate()}>
        もう一度読み込む
      </Button>
    </Message>
  )
}

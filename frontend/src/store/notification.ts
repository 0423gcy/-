import { create } from 'zustand'

interface NotificationState {
  pendingCount: number
  refreshCount: () => Promise<void>
  setCount: (count: number) => void
}

export const useNotificationStore = create<NotificationState>((set) => ({
  pendingCount: 0,
  setCount: (count: number) => set({ pendingCount: count }),
  refreshCount: async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/tickets/?page=1&page_size=1&status=pending')
      const data = await response.json()
      set({ pendingCount: data.total || 0 })
    } catch (error) {
      console.error('刷新通知数量失败', error)
    }
  },
}))

import { useCallback, useEffect, useState } from 'react'

export interface PollState<T> {
  data: T | null
  error: Error | null
  loading: boolean
}

export function usePolling<T>(load: () => Promise<T>, intervalMs: number | null): PollState<T> {
  const [state, setState] = useState<PollState<T>>({ data: null, error: null, loading: true })

  const run = useCallback(async () => {
    try {
      const data = await load()
      setState({ data, error: null, loading: false })
    } catch (error) {
      setState((previous) => ({ ...previous, error: error as Error, loading: false }))
    }
  }, [load])

  useEffect(() => {
    void run()
    if (intervalMs === null) return
    const timer = window.setInterval(() => void run(), intervalMs)
    return () => window.clearInterval(timer)
  }, [run, intervalMs])

  return state
}

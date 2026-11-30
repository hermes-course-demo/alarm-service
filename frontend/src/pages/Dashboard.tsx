import { api } from '../api/client'
import { AlarmTimelineChart } from '../components/AlarmTimelineChart'
import { DeviceList } from '../components/DeviceList'
import { usePolling } from '../usePolling'

const POLL_MS = 10_000

export function Dashboard() {
  const devices = usePolling(api.listDevices, POLL_MS)
  const timeline = usePolling(api.alarmTimeline, POLL_MS)

  return (
    <>
      <section>
        <h2>設備狀態</h2>
        {devices.error && <p className="error">設備資料載入失敗：{devices.error.message}</p>}
        {devices.loading && <p className="muted">載入中…</p>}
        {devices.data && <DeviceList devices={devices.data} />}
      </section>
      <section className="card">
        <h2>全廠 alarm（近 24 小時）</h2>
        {timeline.error && <p className="error">趨勢資料載入失敗：{timeline.error.message}</p>}
        {timeline.data && <AlarmTimelineChart points={timeline.data} />}
      </section>
    </>
  )
}

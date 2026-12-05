import { useCallback, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api/client'
import type { Severity } from '../api/types'
import { AlarmStatsCard } from '../components/AlarmStatsCard'
import { AlarmTable } from '../components/AlarmTable'
import { StatusLight } from '../components/StatusLight'
import { usePolling } from '../usePolling'

const POLL_MS = 10_000

export function DeviceDetail() {
  const deviceId = Number(useParams().deviceId)
  const [severity, setSeverity] = useState<Severity | ''>('')
  const loadDevice = useCallback(() => api.getDevice(deviceId), [deviceId])
  const loadAlarms = useCallback(
    () => api.listDeviceAlarms(deviceId, { limit: 50, severity: severity || undefined }),
    [deviceId, severity],
  )
  const loadStats = useCallback(() => api.getDeviceAlarmStats(deviceId), [deviceId])
  const device = usePolling(loadDevice, POLL_MS)
  const stats = usePolling(loadStats, POLL_MS)
  const alarms = usePolling(loadAlarms, POLL_MS)

  return (
    <>
      <p>
        <Link to="/">← 回到總覽</Link>
      </p>
      {device.error && <p className="error">設備資料載入失敗：{device.error.message}</p>}
      {device.data && (
        <section className="card device-info" data-testid="device-info">
          <h2>{device.data.name}</h2>
          <p className="muted">
            {device.data.line} · {device.data.type}
          </p>
          <StatusLight status={device.data.status} />
          <p>今日 alarm：{device.data.alarms_today}</p>
        </section>
      )}
      {stats.error && <p className="error">統計資料載入失敗：{stats.error.message}</p>}
      {stats.data && <AlarmStatsCard stats={stats.data} />}
      <section className="card">
        <h2>最近 alarm</h2>
        <label htmlFor="alarm-severity-filter">篩選等級</label>{' '}
        <select
          id="alarm-severity-filter"
          value={severity}
          onChange={(event) => setSeverity(event.target.value as Severity | '')}
        >
          <option value="">全部</option>
          <option value="critical">critical</option>
          <option value="major">major</option>
          <option value="minor">minor</option>
          <option value="info">info</option>
        </select>
        {alarms.error && <p className="error">alarm 載入失敗：{alarms.error.message}</p>}
        {alarms.data && <AlarmTable alarms={alarms.data} />}
      </section>
    </>
  )
}

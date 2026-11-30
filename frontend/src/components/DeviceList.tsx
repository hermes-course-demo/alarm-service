import { Link } from 'react-router-dom'
import type { Device } from '../api/types'
import { StatusLight } from './StatusLight'

export function DeviceList({ devices }: { devices: Device[] }) {
  return (
    <ul className="device-grid" data-testid="device-list">
      {devices.map((device) => (
        <li key={device.id} className={`card device-card device-${device.status}`}>
          <Link to={`/devices/${device.id}`} className="device-link">
            <div className="device-name">{device.name}</div>
            <div className="muted">
              {device.line} · {device.type}
            </div>
            <StatusLight status={device.status} />
            <div className="device-count">今日 alarm：{device.alarms_today}</div>
          </Link>
        </li>
      ))}
    </ul>
  )
}

// Mirrors docs/api-spec.md. Keep the two in sync.

export type DeviceStatus = 'running' | 'idle' | 'down'
export type Severity = 'critical' | 'major' | 'minor' | 'info'

export interface Device {
  id: number
  name: string
  line: string
  type: string
  status: DeviceStatus
  alarms_today: number
}

export interface Alarm {
  id: number
  device_id: number
  severity: Severity
  code: string
  message: string
  created_at: string
  acknowledged_at: string | null
}

export interface AlarmStats {
  device_id: number
  window_hours: number
  total: number
  by_severity: Record<Severity, number>
  hourly: { hour: string; count: number }[]
}

export interface TimelinePoint {
  hour: string
  count: number
}

export interface ApiErrorBody {
  error: { code: string; message: string }
}

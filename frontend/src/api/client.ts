import type {
  Alarm,
  AlarmStats,
  ApiErrorBody,
  Device,
  Severity,
  TimelinePoint,
} from './types'

export class ApiError extends Error {
  readonly status: number
  readonly code: string

  constructor(status: number, code: string, message: string) {
    super(message)
    this.status = status
    this.code = code
  }
}

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(path, { headers: { Accept: 'application/json' } })
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as ApiErrorBody | null
    throw new ApiError(
      response.status,
      body?.error.code ?? 'UNKNOWN',
      body?.error.message ?? response.statusText,
    )
  }
  return (await response.json()) as T
}

export const api = {
  listDevices: () => getJson<Device[]>('/api/devices'),
  getDevice: (id: number) => getJson<Device>(`/api/devices/${id}`),
  listDeviceAlarms: (id: number, options: { limit?: number; severity?: Severity } = {}) => {
    const params = new URLSearchParams()
    if (options.limit) params.set('limit', String(options.limit))
    if (options.severity) params.set('severity', options.severity)
    const query = params.toString()
    return getJson<Alarm[]>(`/api/devices/${id}/alarms${query ? `?${query}` : ''}`)
  },
  getDeviceAlarmStats: (id: number, hours = 24) =>
    getJson<AlarmStats>(`/api/devices/${id}/alarm-stats?hours=${hours}`),
  alarmTimeline: (hours = 24) => getJson<TimelinePoint[]>(`/api/alarms/timeline?hours=${hours}`),
}

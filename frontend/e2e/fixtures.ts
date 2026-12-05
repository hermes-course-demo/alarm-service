import type { Page } from '@playwright/test'

const now = new Date('2026-12-05T07:00:00.000Z').getTime()
const hour = 3600_000

export const devices = [
  { id: 1, name: 'A-CNC-01', line: 'Line A', type: 'CNC', status: 'running', alarms_today: 12 },
  { id: 2, name: 'A-Robot-02', line: 'Line A', type: 'Robot', status: 'down', alarms_today: 40 },
]

export const alarms = [
  {
    id: 10,
    device_id: 1,
    severity: 'critical',
    code: 'E900',
    message: 'Emergency stop triggered',
    created_at: new Date(now - 5 * 60_000).toISOString(),
    acknowledged_at: null,
  },
  {
    id: 11,
    device_id: 1,
    severity: 'info',
    code: 'I100',
    message: 'Routine status update',
    created_at: new Date(now - 10 * 60_000).toISOString(),
    acknowledged_at: null,
  },
]

export const timeline = Array.from({ length: 24 }, (_, index) => ({
  hour: new Date(now - (23 - index) * hour).toISOString(),
  count: 20 + (index % 5),
}))

export const alarmStats = {
  device_id: 1,
  window_hours: 24,
  total: 18,
  by_severity: { critical: 2, major: 4, minor: 5, info: 7 },
  hourly: timeline.map((point) => ({ hour: point.hour, count: 1 })),
}

export async function mockApi(page: Page) {
  await page.route('**/api/devices', (route) => route.fulfill({ json: devices }))
  await page.route('**/api/devices/1', (route) => route.fulfill({ json: devices[0] }))
  await page.route('**/api/devices/1/alarms*', (route) => {
    const severity = new URL(route.request().url()).searchParams.get('severity')
    const matchingAlarms = severity ? alarms.filter((alarm) => alarm.severity === severity) : alarms
    return route.fulfill({ json: matchingAlarms })
  })
  await page.route('**/api/devices/1/alarm-stats*', (route) => route.fulfill({ json: alarmStats }))
  await page.route('**/api/alarms/timeline*', (route) => route.fulfill({ json: timeline }))
}

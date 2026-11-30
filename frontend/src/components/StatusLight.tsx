import type { DeviceStatus } from '../api/types'

const LABELS: Record<DeviceStatus, string> = { running: '運轉中', idle: '閒置', down: '停機' }

export function StatusLight({ status }: { status: DeviceStatus }) {
  return (
    <span className="status" data-testid="status-light" data-status={status}>
      <span className={`status-dot status-${status}`} aria-hidden="true" />
      {LABELS[status]}
    </span>
  )
}

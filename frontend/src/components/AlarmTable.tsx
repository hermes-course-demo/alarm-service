import type { Alarm } from '../api/types'

const timeFormat = new Intl.DateTimeFormat('zh-TW', { dateStyle: 'short', timeStyle: 'medium' })

export function AlarmTable({ alarms }: { alarms: Alarm[] }) {
  if (alarms.length === 0) return <p className="muted">沒有 alarm。</p>
  return (
    <table className="alarm-table" data-testid="alarm-table">
      <thead>
        <tr>
          <th>時間</th>
          <th>等級</th>
          <th>代碼</th>
          <th>訊息</th>
          <th>確認</th>
        </tr>
      </thead>
      <tbody>
        {alarms.map((alarm) => (
          <tr key={alarm.id}>
            <td>{timeFormat.format(new Date(alarm.created_at))}</td>
            <td>
              <span className={`severity severity-${alarm.severity}`}>{alarm.severity}</span>
            </td>
            <td>{alarm.code}</td>
            <td>{alarm.message}</td>
            <td>{alarm.acknowledged_at ? '已確認' : '—'}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

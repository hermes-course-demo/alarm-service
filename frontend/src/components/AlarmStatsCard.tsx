import type { AlarmStats, Severity } from '../api/types'

const SEVERITIES: Severity[] = ['critical', 'major', 'minor', 'info']

export function AlarmStatsCard({ stats }: { stats: AlarmStats }) {
  return (
    <section className="card" data-testid="alarm-stats-card">
      <h2>近 {stats.window_hours} 小時統計</h2>
      <div className="stats-grid">
        <div className="stat">
          <div className="stat-value">{stats.total}</div>
          <div className="stat-label">總數</div>
        </div>
        {SEVERITIES.map((severity) => (
          <div key={severity} className="stat">
            <div className={`stat-value severity-text-${severity}`}>
              {stats.by_severity[severity]}
            </div>
            <div className="stat-label">{severity}</div>
          </div>
        ))}
      </div>
    </section>
  )
}

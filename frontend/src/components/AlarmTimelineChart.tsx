import {
  CategoryScale,
  Chart as ChartJS,
  Filler,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from 'chart.js'
import { Line } from 'react-chartjs-2'
import type { TimelinePoint } from '../api/types'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Filler, Tooltip)

const hourFormat = new Intl.DateTimeFormat('zh-TW', { hour: '2-digit', minute: '2-digit' })

export function AlarmTimelineChart({ points }: { points: TimelinePoint[] }) {
  const data = {
    labels: points.map((point) => hourFormat.format(new Date(point.hour))),
    datasets: [
      {
        label: 'alarm 數',
        data: points.map((point) => point.count),
        borderColor: '#2563eb',
        backgroundColor: 'rgba(37, 99, 235, 0.12)',
        fill: true,
        tension: 0.3,
      },
    ],
  }
  return (
    <div className="chart" data-testid="timeline-chart">
      <Line
        data={data}
        options={{
          animation: false,
          maintainAspectRatio: false,
          scales: { y: { beginAtZero: true } },
        }}
      />
    </div>
  )
}

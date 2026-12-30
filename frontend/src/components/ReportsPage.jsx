import { Card } from '../ui.jsx'
import { fileUrl } from '../api.js'

export default function ReportsPage({ history, onOpen }) {
  if (history.length === 0) {
    return (
      <Card>
        <h2 className="text-lg font-bold">No reports yet</h2>
        <p className="text-slate-700">Finished scans appear here until the server restarts.</p>
      </Card>
    )
  }
  return (
    <ul className="space-y-3">
      {history.map((h) => (
        <li key={h.id}>
          <Card className="flex flex-wrap items-center gap-x-8 gap-y-3">
            <div className="min-w-0 flex-1">
              <div className="break-all font-bold">{h.source}</div>
              <div className="text-sm text-slate-600">{h.time}</div>
            </div>
            <dl className="flex gap-6 text-center">
              <div><dt className="text-xs text-slate-600">Score</dt><dd className="text-xl font-extrabold">{Math.round(h.overall)}</dd></div>
              <div><dt className="text-xs text-slate-600">Grade</dt><dd className="text-xl font-extrabold">{h.grade}</dd></div>
              <div><dt className="text-xs text-slate-600">Issues</dt><dd className="text-xl font-extrabold">{h.issues}</dd></div>
            </dl>
            <div className="flex gap-2">
              <button type="button" onClick={() => onOpen(h.id)} className="rounded-lg bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark">Open</button>
              <a href={fileUrl(h.id, 'report.html')} download className="rounded-lg border border-slate-300 px-4 py-2 font-semibold text-indigo-900 hover:bg-slate-50">Download HTML</a>
            </div>
          </Card>
        </li>
      ))}
    </ul>
  )
}

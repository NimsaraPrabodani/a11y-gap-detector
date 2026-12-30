import { Fragment, useMemo, useState } from 'react'
import { CAT_NAME, Card, SEV_STYLE } from '../ui.jsx'
import { fileUrl } from '../api.js'

const FILTERS = [
  ['all', 'All'], ['critical', 'Critical'], ['serious', 'Serious'], ['moderate', 'Moderate'], ['review', 'Manual review'],
]

export default function IssuesTable({ scanId, issues }) {
  const [filter, setFilter] = useState('all')
  const [open, setOpen] = useState(null)

  const rows = useMemo(() => issues.filter((i) => {
    if (filter === 'all') return true
    if (filter === 'review') return i.status === 'review'
    return i.status === 'fail' && i.severity === filter
  }), [issues, filter])

  const btn = 'rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-indigo-900 hover:bg-slate-50'

  return (
    <Card aria-labelledby="issues-title" className="min-w-0">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h2 id="issues-title" className="text-lg font-bold">🚩 Accessibility Issues</h2>
        <div className="flex gap-2">
          <a className={btn} href={fileUrl(scanId, 'issues.csv')} download>⬇ Export CSV</a>
          <a className={`${btn} !border-0 !bg-violet-report !text-white`} href={fileUrl(scanId, 'report.pdf')} download>📄 Download PDF</a>
        </div>
      </div>

      <div role="group" aria-label="Filter issues" className="mb-3 flex flex-wrap gap-2">
        {FILTERS.map(([id, label]) => (
          <button key={id} type="button" aria-pressed={filter === id} onClick={() => setFilter(id)}
            className={`rounded-full px-3 py-1 text-sm font-semibold ${filter === id ? 'bg-navy-900 text-white' : 'bg-slate-100 text-slate-800 hover:bg-slate-200'}`}>
            {label}
          </button>
        ))}
      </div>

      <div className="max-h-[430px] overflow-auto" tabIndex={0} role="region" aria-label="Issues table, scrollable">
        <table className="w-full border-collapse text-sm">
          <thead className="sticky top-0 bg-slate-100 text-left">
            <tr>{['#', 'Severity', 'Category', 'Rule', 'WCAG', 'Problem', 'Source', 'Details'].map((h) => (
              <th key={h} scope="col" className="px-2 py-2 font-semibold">{h}</th>))}
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 && <tr><td colSpan={8} className="px-2 py-6 text-center text-slate-600">No issues in this view.</td></tr>}
            {rows.map((i) => (
              <Fragment key={i.number}>
                <tr className="border-b border-slate-100 align-top">
                  <td className="px-2 py-2">{i.number}</td>
                  <td className="px-2 py-2"><span className={`whitespace-nowrap rounded-full px-3 py-0.5 text-xs font-bold ${SEV_STYLE[i.severity]}`}>{i.severity[0].toUpperCase() + i.severity.slice(1)}</span></td>
                  <td className="px-2 py-2">{CAT_NAME[i.category]}</td>
                  <td className="px-2 py-2"><code>{i.rule}</code></td>
                  <td className="px-2 py-2">{i.wcag}</td>
                  <td className="px-2 py-2">{i.message}{i.status === 'review' && <em> (manual review)</em>}</td>
                  <td className="px-2 py-2 capitalize">{i.source}</td>
                  <td className="px-2 py-2">
                    <button type="button" aria-expanded={open === i.number} onClick={() => setOpen(open === i.number ? null : i.number)}
                      className="rounded border border-slate-300 px-2 py-1 text-xs font-semibold hover:bg-slate-50">
                      {open === i.number ? 'Hide' : 'Show'}<span className="sr-only"> details for issue {i.number}</span>
                    </button>
                  </td>
                </tr>
                {open === i.number && (
                  <tr className="border-b border-slate-100 bg-slate-50">
                    <td colSpan={8} className="px-4 py-3">
                      <p className="mb-1 text-xs font-bold uppercase text-slate-600">Element</p>
                      <pre className="overflow-x-auto whitespace-pre-wrap rounded bg-slate-100 p-2 text-xs">{i.html}</pre>
                      {i.explanation && <p className="mt-3"><strong>Why it matters:</strong> {i.explanation}</p>}
                      {i.fixStatus === 'verified' && (<>
                        <p className="mt-3 text-xs font-bold uppercase text-green-800">Suggested fix (re-checked, passes)</p>
                        <pre className="overflow-x-auto whitespace-pre-wrap rounded bg-green-50 p-2 text-xs">{i.fix}</pre></>)}
                      {i.fixStatus === 'unverified' && <p className="mt-3 text-amber-800">A fix was drafted but did not pass the re-check, so it is not shown (unverified).</p>}
                    </td>
                  </tr>
                )}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  )
}

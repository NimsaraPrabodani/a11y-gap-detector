import { CAT_NAME, Card, Gauge, Ring } from '../ui.jsx'
import { fileUrl } from '../api.js'
import IssuesTable from './IssuesTable.jsx'

export default function Results({ scanId, result }) {
  const gradeColor = result.overall >= 80 ? 'bg-green-100 text-green-800' : result.overall >= 60 ? 'bg-yellow-100 text-yellow-900' : 'bg-red-100 text-red-800'
  const btn = 'rounded-lg border border-slate-300 bg-white px-4 py-2 text-center font-semibold text-indigo-900 hover:bg-slate-50'

  return (
    <div className="mt-5 space-y-5">
      <p className="text-sm text-slate-700">Results for <strong className="break-all">{result.source}</strong></p>

      <div className="grid gap-5 lg:grid-cols-3">
        <Card aria-labelledby="overview-title">
          <h2 id="overview-title" className="sr-only">Accessibility overview</h2>
          <div className="flex flex-wrap items-center gap-5">
            <Ring score={result.overall} />
            <div>
              <div className="font-semibold text-slate-700">Overall Score</div>
              <div className="text-4xl font-extrabold">{Math.round(result.overall)}%</div>
              <div className={`mt-2 inline-block rounded-xl px-5 py-2 text-xl font-extrabold ${gradeColor}`}>Grade: {result.grade}</div>
            </div>
            <div className="flex items-center gap-2">
              <span aria-hidden="true" className="text-4xl text-red-600">⚠</span>
              <div>
                <div className="font-semibold text-slate-700">Total Issues</div>
                <div className="text-4xl font-extrabold">{result.failCount}</div>
                {result.reviewCount > 0 && <div className="text-xs text-slate-600">+ {result.reviewCount} to review</div>}
              </div>
            </div>
          </div>
        </Card>

        <Card aria-labelledby="cat-title" className="lg:col-span-2">
          <h2 id="cat-title" className="mb-3 text-lg font-bold">Category Analysis</h2>
          <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-6">
            {Object.keys(CAT_NAME).map((k) => <Gauge key={k} name={k} score={result.categories[k]} />)}
          </ul>
        </Card>
      </div>

      <div className="grid gap-5 xl:grid-cols-[1.45fr_1fr]">
        <IssuesTable scanId={scanId} issues={result.issues} />
        <Card aria-labelledby="shot-title" className="min-w-0">
          <h2 id="shot-title" className="mb-3 text-lg font-bold">Issues on the Page</h2>
          {result.hasScreenshot ? (
            <div className="max-h-[520px] overflow-auto rounded border border-slate-200" tabIndex={0} role="region" aria-label="Page screenshot, scrollable">
              <img src={fileUrl(scanId, 'screenshot')} alt="Page screenshot with numbered boxes marking each accessibility issue" className="w-full" />
            </div>
          ) : <p className="text-slate-600">No screenshot available.</p>}
        </Card>
      </div>

      <Card aria-labelledby="gen-title">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 id="gen-title" className="text-lg font-bold">📄 Generate Report</h2>
            <p className="text-sm text-slate-700">Download a detailed report with findings and recommendations.</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <a className={`${btn} !border-0 !bg-violet-report !text-white`} href={fileUrl(scanId, 'report.pdf')} download>⬇ Download PDF Report</a>
            <a className={btn} href={fileUrl(scanId, 'report.html')} download>⬇ HTML Report</a>
            <a className={btn} href={fileUrl(scanId, 'issues.csv')} download>⬇ Download CSV Report</a>
          </div>
        </div>
      </Card>
    </div>
  )
}

import { useCallback, useEffect, useState } from 'react'
import Sidebar from './components/Sidebar.jsx'
import ScanCard from './components/ScanCard.jsx'
import Results from './components/Results.jsx'
import ReportsPage from './components/ReportsPage.jsx'
import AboutPage from './components/AboutPage.jsx'
import { getScan, listScans, startScan } from './api.js'

export default function App() {
  const [page, setPage] = useState('home')
  const [job, setJob] = useState(null)       // {id, status, progress, message, result, error}
  const [error, setError] = useState('')
  const [history, setHistory] = useState([])

  const busy = job?.status === 'queued' || job?.status === 'running'

  const refreshHistory = useCallback(() => { listScans().then(setHistory).catch(() => {}) }, [])
  useEffect(() => { refreshHistory() }, [refreshHistory])

  // poll the backend while a scan is running
  useEffect(() => {
    if (!job?.id || !busy) return undefined
    const timer = setInterval(async () => {
      try {
        const j = await getScan(job.id)
        setJob(j)
        if (j.status === 'done') refreshHistory()
      } catch (e) {
        setError(e.message)
      }
    }, 800)
    return () => clearInterval(timer)
  }, [job?.id, busy, refreshHistory])

  async function onScan(payload) {
    setError('')
    try {
      const id = await startScan(payload)
      setJob({ id, status: 'queued', progress: 0, message: 'Queued...', result: null, error: '' })
    } catch (e) {
      setError(e.message)
    }
  }

  async function openReport(id) {
    try {
      setJob(await getScan(id))
      setPage('home')
    } catch (e) {
      setError(e.message)
    }
  }

  const status = busy ? 'Scanning…' : job?.status === 'done' ? 'Scan complete' : (job?.status === 'error' || error) ? 'Error' : 'Ready'
  const pill = status === 'Error' ? 'bg-red-100 text-red-800' : status === 'Scanning…' ? 'bg-blue-100 text-blue-900' : 'bg-green-100 text-green-800'

  return (
    <div className="flex min-h-full flex-col md:flex-row">
      <Sidebar page={page} onPage={setPage} />
      <main className="min-w-0 flex-1 p-5 md:p-8">
        <header className="mb-5 flex flex-wrap items-start justify-between gap-3">
          <div>
            <h1 className="text-4xl font-extrabold leading-tight">A11y Gap Detector</h1>
            <p className="mt-1 text-slate-800">Scan any webpage or HTML file to find accessibility issues and get an instant report.</p>
          </div>
          <span role="status" className={`rounded-full px-5 py-2 font-bold ${pill}`}>{status === 'Error' ? '✖' : '✔'} {status}</span>
        </header>

        {page === 'home' && (
          <>
            <ScanCard busy={busy} progress={job?.progress ?? 0} message={job?.message ?? ''}
              error={error || (job?.status === 'error' ? job.error : '')} onScan={onScan} />
            {job?.status === 'done' && job.result
              ? <Results scanId={job.id} result={job.result} />
              : !busy && (
                <section className="mt-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
                  <h2 className="text-lg font-bold">No results yet</h2>
                  <p className="font-semibold text-slate-700">Enter a URL or upload an HTML file, then press Scan.</p>
                </section>
              )}
          </>
        )}
        {page === 'reports' && <ReportsPage history={history} onOpen={openReport} />}
        {page === 'about' && <AboutPage />}
      </main>
    </div>
  )
}

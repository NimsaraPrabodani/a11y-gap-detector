import { useState } from 'react'
import { Card } from '../ui.jsx'

const TABS = [
  { id: 'url', label: '🔗 URL Input' },
  { id: 'file', label: '📄 HTML File Upload' },
]

export default function ScanCard({ busy, progress, message, error, onScan }) {
  const [tab, setTab] = useState('url')
  const [url, setUrl] = useState('https://example.com')
  const [file, setFile] = useState(null)
  const [useAi, setUseAi] = useState(false)
  const [localError, setLocalError] = useState('')

  function submit(e) {
    e.preventDefault()
    setLocalError('')
    if (tab === 'url') {
      if (!url.trim()) return setLocalError('Enter a page address first, for example https://example.com')
      onScan({ url: url.trim(), useAi })
    } else {
      if (!file) return setLocalError('Choose an HTML file first.')
      onScan({ file, useAi })
    }
  }

  const shownError = localError || error

  return (
    <Card aria-labelledby="scan-title">
      <h2 id="scan-title" className="mb-4 text-lg font-bold">Website Scanning</h2>

      <div role="tablist" aria-label="Scan source" className="mb-4 flex gap-2">
        {TABS.map((t) => (
          <button key={t.id} id={`tab-${t.id}`} role="tab" type="button" aria-selected={tab === t.id}
            aria-controls={`panel-${t.id}`} onClick={() => setTab(t.id)}
            className={`rounded-lg px-4 py-2 font-semibold ${tab === t.id ? 'bg-brand text-white' : 'bg-slate-100 text-indigo-900 hover:bg-slate-200'}`}>
            {t.label}
          </button>
        ))}
      </div>

      <form onSubmit={submit} noValidate>
        <div className="flex flex-col gap-3 sm:flex-row">
          <div role="tabpanel" id={`panel-${tab}`} aria-labelledby={`tab-${tab}`} className="flex-1">
            {tab === 'url' ? (
              <>
                <label htmlFor="url" className="sr-only">Page address</label>
                <input id="url" type="text" inputMode="url" value={url} onChange={(e) => setUrl(e.target.value)}
                  placeholder="https://example.com"
                  className="h-12 w-full rounded-lg border border-slate-300 bg-white px-4 text-base" />
              </>
            ) : (
              <>
                <label htmlFor="file" className="sr-only">HTML file</label>
                <input id="file" type="file" accept=".html,.htm" onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                  className="w-full rounded-lg border border-dashed border-slate-400 bg-white p-3 text-sm file:mr-3 file:rounded-md file:border-0 file:bg-slate-100 file:px-3 file:py-2 file:font-semibold" />
              </>
            )}
          </div>
          <button type="submit" disabled={busy}
            className="h-12 rounded-lg bg-brand px-8 font-bold text-white hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-60">
            ▶ {busy ? 'Scanning…' : 'Scan'}
          </button>
        </div>

        <label className="mt-4 flex items-center gap-2 text-sm">
          <input type="checkbox" checked={useAi} onChange={(e) => setUseAi(e.target.checked)} className="h-4 w-4" />
          Add AI explanations and verified fixes (Gemini, slower)
        </label>
      </form>

      <div aria-live="polite" className="mt-4">
        {busy && (
          <div>
            <div role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={progress}
              aria-label="Scan progress" className="h-3 overflow-hidden rounded-full bg-slate-200">
              <div className="h-full bg-brand transition-all" style={{ width: `${progress}%` }} />
            </div>
            <p className="mt-2 text-sm text-slate-700">{message}</p>
          </div>
        )}
      </div>
      {shownError && <p role="alert" className="mt-3 rounded-lg bg-red-50 p-3 text-sm font-medium text-red-800">Scan failed: {shownError}</p>}
    </Card>
  )
}

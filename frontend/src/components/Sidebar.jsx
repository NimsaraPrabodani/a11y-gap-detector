const ITEMS = [
  { id: 'home', label: 'Home', icon: '🏠' },
  { id: 'reports', label: 'Reports', icon: '📄' },
  { id: 'about', label: 'About', icon: 'ⓘ' },
]

export default function Sidebar({ page, onPage }) {
  return (
    <aside className="flex w-full shrink-0 flex-col bg-gradient-to-b from-navy-800 to-navy-900 p-5 text-indigo-50 md:w-64">
      <div className="py-4 text-center">
        <div aria-hidden="true" className="mx-auto mb-3 flex h-16 w-16 items-center justify-center rounded-full border-4 border-white text-3xl">♿</div>
        <div className="text-xl font-extrabold leading-tight">A11y<br />Gap Detector</div>
      </div>

      <nav aria-label="Main" className="mt-4 flex gap-2 md:flex-col">
        {ITEMS.map((it) => (
          <button key={it.id} type="button" onClick={() => onPage(it.id)}
            aria-current={page === it.id ? 'page' : undefined}
            className={`flex items-center gap-3 rounded-lg px-4 py-3 text-left font-semibold transition hover:bg-white/10 ${page === it.id ? 'bg-brand text-white' : ''}`}>
            <span aria-hidden="true">{it.icon}</span>{it.label}
          </button>
        ))}
      </nav>

      <div className="mt-auto hidden pt-10 md:block">
        <p className="text-lg leading-snug text-indigo-100">Building a more accessible web for everyone.</p>
        <svg viewBox="0 0 230 90" className="my-4 w-full" aria-hidden="true">
          <path d="M0 60 C40 20 80 90 130 50 S200 20 230 40" fill="none" stroke="#6d5bd0" strokeWidth="14" opacity=".55" />
        </svg>
        <div className="rounded-xl border border-white p-3 text-center font-semibold">Accessibility Matters ♡</div>
      </div>
    </aside>
  )
}

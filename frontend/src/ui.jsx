export const CAT_NAME = {
  images: 'Image Accessibility',
  contrast: 'Colour & Contrast',
  size: 'Touch Target Size',
  forms: 'Forms & Labels',
  headings: 'Navigation & Structure',
  other: 'Links, Buttons & Page',
}
export const CAT_ICON = { images: '🖼', contrast: '☀', size: '👆', forms: '☰', headings: '➤', other: '</>' }

export const scoreColor = (s) => (s >= 80 ? '#16a34a' : s >= 60 ? '#d97706' : '#dc2626')

export function Card({ children, className = '', ...rest }) {
  return (
    <section className={`rounded-2xl border border-slate-200 bg-white p-5 shadow-sm ${className}`} {...rest}>
      {children}
    </section>
  )
}

export function Ring({ score }) {
  return (
    <svg viewBox="0 0 120 120" width="150" height="150" role="img" aria-label={`Overall score ${Math.round(score)} out of 100`}>
      <circle cx="60" cy="60" r="52" fill="none" stroke="#e5e7eb" strokeWidth="10" />
      <circle cx="60" cy="60" r="52" fill="none" stroke={scoreColor(score)} strokeWidth="10"
        strokeLinecap="round" pathLength="100" strokeDasharray={`${score} 100`} transform="rotate(-90 60 60)" />
      <text x="60" y="64" textAnchor="middle" fontSize="32" fontWeight="800" fill="#15133b">{Math.round(score)}</text>
      <text x="60" y="84" textAnchor="middle" fontSize="12" fill="#475569">/100</text>
    </svg>
  )
}

export function Gauge({ name, score }) {
  const none = score == null
  const arc = 'M10 55 A40 40 0 0 1 90 55'
  const text = none ? 'N/A' : `${Math.round(score)}%`
  return (
    <li className="text-center">
      <svg viewBox="0 0 100 62" className="w-full" role="img" aria-label={`${CAT_NAME[name]}: ${text}`}>
        <path d={arc} fill="none" stroke="#e5e7eb" strokeWidth="8" strokeLinecap="round" />
        <path d={arc} fill="none" stroke={none ? '#cbd5e1' : scoreColor(score)} strokeWidth="8"
          strokeLinecap="round" pathLength="100" strokeDasharray={`${none ? 0 : score} 100`} />
        <text x="50" y="46" textAnchor="middle" fontSize="15" fill="#334155">{CAT_ICON[name]}</text>
      </svg>
      <div className="text-xs leading-tight text-slate-700">{CAT_NAME[name]}</div>
      <div className="text-base font-extrabold text-navy-900">{text}</div>
    </li>
  )
}

export const SEV_STYLE = {
  critical: 'bg-red-100 text-red-800',
  serious: 'bg-orange-100 text-orange-900',
  moderate: 'bg-yellow-100 text-yellow-900',
}

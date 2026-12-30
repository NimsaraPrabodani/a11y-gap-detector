async function parse(r) {
  if (r.ok) return r.json()
  let detail = r.statusText
  try { detail = (await r.json()).detail || detail } catch { /* not JSON */ }
  throw new Error(typeof detail === 'string' ? detail : 'Request failed')
}

export async function startScan({ url, file, useAi }) {
  const fd = new FormData()
  if (file) fd.append('file', file)
  else fd.append('url', url)
  fd.append('use_ai', useAi ? 'true' : 'false')
  const data = await parse(await fetch('/api/scans', { method: 'POST', body: fd }))
  return data.id
}

export const getScan = async (id) => parse(await fetch(`/api/scans/${id}`))
export const listScans = async () => parse(await fetch('/api/scans'))
export const fileUrl = (id, name) => `/api/scans/${id}/${name}`

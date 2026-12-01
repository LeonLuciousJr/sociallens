// Only public configuration belongs in VITE_* variables.
function apiOrigin() {
  const value = (import.meta.env.VITE_API_ORIGIN || '').trim().replace(/\/+$/, '')
  if (!value) return ''
  const url = new URL(value)
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password
    || url.pathname !== '/' || url.search || url.hash) {
    throw new Error('VITE_API_ORIGIN must be an HTTP(S) origin without a path or credentials.')
  }
  return url.origin
}

export function apiUrl(path) {
  // Never send a Bearer token to a URL supplied by an API response.
  if (!path.startsWith('/') || path.startsWith('//') || path.includes('\\')) throw new Error('Expected a local API route.')
  return `${apiOrigin()}${path}`
}

export function mediaUrl(value) {
  const origin = apiOrigin()
  return origin ? new URL(value, `${origin}/`).href : value
}

// Cliente HTTP centralizado: agrega Bearer token y maneja errores 401/429/422
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export function getToken() {
  return localStorage.getItem('token')
}

export function setToken(token) {
  localStorage.setItem('token', token)
}

export function clearToken() {
  localStorage.removeItem('token')
}

function parseError(data, status) {
  if (status === 429) return 'Demasiados intentos, esperá un minuto y volvé a intentar.'
  const detail = data?.detail
  if (Array.isArray(detail)) return detail.map((d) => d.msg || JSON.stringify(d)).join(' | ')
  if (typeof detail === 'string') return detail
  return `Error (${status})`
}

export async function api(path, { method = 'GET', body, form = false, auth = true } = {}) {
  const headers = {}
  let payload = undefined
  if (form) {
    headers['Content-Type'] = 'application/x-www-form-urlencoded'
    payload = new URLSearchParams(body).toString()
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  if (auth) {
    const token = getToken()
    if (token) headers['Authorization'] = `Bearer ${token}`
  }

  const res = await fetch(`${API_URL}${path}`, { method, headers, body: payload })
  const text = await res.text()
  let data = null
  try { data = text ? JSON.parse(text) : null } catch { data = text }

  if (!res.ok) {
    const err = new Error(parseError(data, res.status))
    err.status = res.status
    err.data = data
    throw err
  }
  return data
}

function resolveApiBaseUrl() {
  const raw = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '')
  if (!raw) return 'http://localhost:8000'
  const withScheme =
    raw.startsWith('http://') || raw.startsWith('https://') ? raw : `https://${raw}`
  try {
    const parsed = new URL(withScheme)
    if (!parsed.hostname.includes('.') && parsed.hostname !== 'localhost') {
      parsed.hostname = `${parsed.hostname}.onrender.com`
    }
    return parsed.toString().replace(/\/+$/, '')
  } catch {
    return withScheme
  }
}

const API_BASE_URL = resolveApiBaseUrl()

export function warmUpBackend() {
  fetch(`${API_BASE_URL}/api/v1/health`).catch(() => {})
}

export async function apiRequest(path, { method = 'GET', body, token, isFormData = false } = {}) {
  const headers = {}
  if (token) {
    headers.Authorization = `Bearer ${token}`
  }
  if (!isFormData && body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }

  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: isFormData ? body : body !== undefined ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new Error(
      `Unable to reach the ASTER API at ${API_BASE_URL}. Ensure the FastAPI backend is running.`
    )
  }

  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((err) => err.msg).join(', ')
      : data.detail || `Request failed (${response.status})`
    throw new Error(detail)
  }
  return data
}

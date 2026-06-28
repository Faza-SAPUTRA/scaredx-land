const configuredApiBase = String(import.meta.env.VITE_CONTROLLER_API_BASE || '').trim()
const localHostnames = new Set(['127.0.0.1', 'localhost'])
const defaultApiBase = localHostnames.has(window.location.hostname)
  ? '/api'
  : 'http://127.0.0.1:8765/api'
const apiBase = (configuredApiBase || defaultApiBase).replace(/\/$/, '')
const remoteBridge = apiBase.startsWith('http://') || apiBase.startsWith('https://')

async function request(path, options = {}) {
  const response = await fetch(resolveApiPath(path), {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  const contentType = response.headers.get('content-type') || ''
  const body = contentType.includes('application/json') ? await response.json() : await response.text()
  if (!response.ok) {
    throw new Error(body.error || body || 'Request failed.')
  }
  return body
}

function resolveApiPath(path) {
  const suffix = path.startsWith('/api/') ? path.slice(4) : path
  return `${apiBase}${suffix}`
}

export const api = {
  bridge: {
    apiBase,
    remote: remoteBridge,
  },
  authStatus: () => request('/api/auth/status'),
  login: (payload) => request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  config: () => request('/api/config'),
  status: () => request('/api/status'),
  logs: () => request('/api/logs'),
  mobileAccess: () => request('/api/mobile/access'),
  flasherStatus: () => request('/api/flasher/status'),
  flasherPorts: () => request('/api/flasher/ports'),
  prepareFlasher: () => request('/api/flasher/prepare', { method: 'POST' }),
  downloadFirmware: () => request('/api/flasher/download', { method: 'POST' }),
  selectFirmware: (id) => request('/api/flasher/firmware', { method: 'POST', body: JSON.stringify({ id }) }),
  flashFirmware: () => request('/api/flasher/flash', { method: 'POST' }),
  cancelFlasher: () => request('/api/flasher/cancel', { method: 'POST' }),
  connectHardware: () => request('/api/hardware/connect', { method: 'POST' }),
  disconnectHardware: () => request('/api/hardware/disconnect', { method: 'POST' }),
  patchConfig: (patch) => request('/api/config', { method: 'PATCH', body: JSON.stringify(patch) }),
  profiles: () => request('/api/profiles'),
  createProfile: (name) => request('/api/profiles', { method: 'POST', body: JSON.stringify({ name }) }),
  loadProfile: (name) => request(`/api/profiles/${encodeURIComponent(name)}/load`, { method: 'POST' }),
  deleteProfile: (name) => request(`/api/profiles/${encodeURIComponent(name)}`, { method: 'DELETE' }),
  importProfile: (name, content) => request('/api/profiles/import', {
    method: 'POST',
    body: JSON.stringify({ name, content }),
  }),
  exportProfileUrl: (name) => resolveApiPath(`/api/profiles/${encodeURIComponent(name)}/export`),
}

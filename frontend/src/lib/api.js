const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

export async function startResearch(topic) {
  const res = await fetch(`${BASE_URL}/research/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic }),
  })
  if (!res.ok) throw new Error(`Failed to start research (${res.status})`)
  return res.json()
}

export function streamProgress(jobId, onEvent, onError) {
  const source = new EventSource(`${BASE_URL}/research/${jobId}/stream`)
  source.onmessage = (e) => {
    try {
      const data = JSON.parse(e.data)
      onEvent(data)
      if (data.status === 'complete' || data.status === 'error') {
        source.close()
      }
    } catch (err) {
      // ignore malformed frame, keep listening
    }
  }
  source.onerror = () => {
    onError?.()
    source.close()
  }
  return () => source.close()
}

export async function getResult(jobId) {
  const res = await fetch(`${BASE_URL}/research/${jobId}/result`)
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Failed to fetch result (${res.status})`)
  }
  return res.json()
}

export async function getNotes(jobId) {
  const res = await fetch(`${BASE_URL}/research/${jobId}/notes`)
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Failed to fetch notes (${res.status})`)
  }
  return res.json()
}

export async function sendChatMessage(jobId, message) {
  const res = await fetch(`${BASE_URL}/research/${jobId}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Chat request failed (${res.status})`)
  }
  return res.json()
}

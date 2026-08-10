const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';
export async function processSignal(signal) {
  const r = await fetch(`${API_URL}/process-signal`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({signal}) });
  if (!r.ok) throw new Error((await r.json()).error || 'request failed');
  return r.json();
}

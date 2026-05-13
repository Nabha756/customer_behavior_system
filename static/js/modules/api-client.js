export async function getJSON(url, token = null) {
  const headers = token ? { Authorization: `Bearer ${token}` } : {};
  const res = await fetch(url, { headers });
  const raw = await res.text();
  let data;
  try {
    data = JSON.parse(raw);
  } catch (_) {
    throw new Error(`Non-JSON response from ${url}: ${raw.slice(0, 140)}`);
  }
  if (!res.ok) throw new Error(data.error || `Request failed: ${url}`);
  return data;
}

export async function postJSON(url, payload, token = null) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(url, {
    method: "POST",
    headers,
    body: JSON.stringify(payload),
  });
  const raw = await res.text();
  let data;
  try {
    data = JSON.parse(raw);
  } catch (_) {
    throw new Error(`Non-JSON response from ${url}: ${raw.slice(0, 140)}`);
  }
  if (!res.ok) throw new Error(data.error || `Request failed: ${url}`);
  return data;
}

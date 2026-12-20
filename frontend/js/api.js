export function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}

export async function getJson(path) {
  const response = await fetch(path, {headers: {"Accept": "application/json"}});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  return data;
}

export function table(headers, rows, emptyMessage = "No records available.") {
  if (!rows.length) return `<p class="subtle">${escapeHtml(emptyMessage)}</p>`;
  return `<div class="table-wrap"><table><thead><tr>${headers.map(header => `<th>${escapeHtml(header.label)}</th>`).join("")}</tr></thead><tbody>${rows.map(row => `<tr>${headers.map(header => `<td>${header.render ? header.render(row) : escapeHtml(row[header.key])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

export function metric(label, value, note = "") {
  return `<article class="metric"><div class="metric-label">${escapeHtml(label)}</div><div class="metric-value">${escapeHtml(value ?? "Not recorded")}</div><div class="metric-note">${escapeHtml(note)}</div></article>`;
}

export function csvLink(code) {
  return `/api/query/${encodeURIComponent(code)}/csv`;
}

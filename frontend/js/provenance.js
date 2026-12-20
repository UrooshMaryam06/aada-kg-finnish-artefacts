import {escapeHtml, getJson, table} from "./api.js";

export async function renderProvenance() {
  const state = document.getElementById("provenanceState");
  if (state) state.textContent = "Loading provenance…";
  const data = await getJson("/api/provenance");
  const selected = Object.entries(data.selected).map(([sheet, row]) => ({sheet,...row}));
  document.getElementById("includedSheets").innerHTML = table([
    {key:"sheet",label:"Sheet"},{key:"period",label:"Period"},{key:"class",label:"Class"},
    {key:"records",label:"Records",render:row=>Number(row.records).toLocaleString()},
  ], selected);
  document.getElementById("excludedSheets").innerHTML = table([
    {key:"sheet",label:"Sheet"},{key:"workbook",label:"Workbook"},
    {key:"records",label:"Catalogue rows",render:row=>Number(row.records).toLocaleString()},
  ], data.excluded, "The generated inventory contains no excluded catalogue sheets.");
  document.getElementById("provenanceText").innerHTML = `<p>Dataset DOI: <a href="https://doi.org/${escapeHtml(data.datasetDoi)}">${escapeHtml(data.datasetDoi)}</a></p><h3>Dataset quality notes</h3><pre>${escapeHtml(data.sourceNotes)}</pre><h3>Attribution and licence note</h3><pre>${escapeHtml(data.attribution)}</pre>`;
  document.getElementById("evidenceTable").innerHTML = table([
    {key:"name",label:"Evidence file"},
    {key:"path",label:"Project path",render:row=>row.path
      ? `<a href="/api/evidence?path=${encodeURIComponent(row.path)}">${escapeHtml(row.path)}</a>`
      : row.url ? `<a href="${escapeHtml(row.url)}" target="_blank" rel="noopener">${escapeHtml(row.url)}</a>` : "URL not recorded"},
    {key:"reference",label:"Evidence note"},
    {key:"available",label:"Status",render:row=>row.available ? "Available" : row.reference ? "Proposal reference only" : "Not present"},
  ], data.evidence, "No non-RDF evidence is recorded.");
  if (state) state.textContent = `Loaded ${selected.length} included sheets, ${data.excluded.length} excluded catalogue sheets and project evidence files.`;
}

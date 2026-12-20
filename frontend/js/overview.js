import {escapeHtml, getJson, metric, table} from "./api.js";

function chart(container, values, total, colors = {}) {
  const rows = Object.entries(values);
  const max = Math.max(1, ...rows.map(([, value]) => Number(value)));
  const colorMap = colors || {};
  container.innerHTML = rows.length ? rows.map(([name, value]) => `
    <div class="chart-row">
      <span>${escapeHtml(name.replace("Age", " Age"))}</span>
      <div class="bar-track" role="img" aria-label="${escapeHtml(name)}: ${Number(value).toLocaleString()}">
        <div class="bar" style="width:${Number(value) / max * 100}%;background:${colorMap[name] || "var(--accent)"}"></div>
      </div>
      <strong>${Number(value).toLocaleString()}${total ? ` · ${(Number(value) / total * 100).toFixed(1)}%` : ""}</strong>
    </div>`).join("") : `<p class="subtle">No generated chart data available.</p>`;
}

export async function renderOverview() {
  const state = document.getElementById("overviewState");
  state.textContent = "Loading project metrics…";
  const [stats, provenance] = await Promise.all([getJson("/api/stats"), getJson("/api/provenance")]);
  document.getElementById("metrics").innerHTML = [
    metric("Catalogue records", Number(stats.total).toLocaleString(), "Normalized selected subset"),
    metric("Asserted + schema triples", Number(stats.asserted_triples).toLocaleString(), "Reconciliation output"),
    metric("OWL-RL inferred triples", Number(stats.inferred_triples).toLocaleString(), "Saved full closure metrics"),
    metric("Ontology classes", stats.classes_count, `${stats.object_properties} object + ${stats.datatype_properties} datatype properties`),
    metric("Reviewed external links", stats.external_links, "Verified link ledger"),
    metric("Competency questions", stats.competency_questions, "SPARQL files in project"),
    metric("Tests passed", stats.tests_passed === null ? "Not recorded" : stats.tests_passed, stats.test_status),
  ].join("");
  const sheetRows = Object.entries(provenance.selected).map(([sheet, info]) => ({sheet, ...info}));
  document.getElementById("sheetTable").innerHTML = table([
    {key:"sheet",label:"Sheet"},{key:"period",label:"Period"},{key:"class",label:"Class"},
    {key:"records",label:"Records",render:row=>Number(row.records).toLocaleString()},
  ], sheetRows);
  chart(document.getElementById("periodChart"), stats.periods, stats.total, {StoneAge:"#6a7782",BronzeAge:"#788792",IronAge:"#87949e"});
  chart(document.getElementById("classChart"), stats.classes, stats.total);
  document.getElementById("testSummary").innerHTML = `<p>${escapeHtml(stats.test_status)}: <strong>${escapeHtml(stats.tests_passed ?? "No test log")}</strong></p><p>GraphDB: <span class="status-partial">${escapeHtml(stats.graphdb)}</span></p><p>Selected workbook sheets total ${Number(stats.total).toLocaleString()} rows.</p>`;
  state.textContent = `Loaded ${Number(stats.total).toLocaleString()} normalized records from generated project outputs.`;
}

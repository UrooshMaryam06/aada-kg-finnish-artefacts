import {escapeHtml, getJson, table} from "./api.js";

let page = 1;
const pageSize = 25;
let currentFilters = {};
let debounce;

function queryString() {
  const params = new URLSearchParams({page, limit:pageSize, ...currentFilters});
  for (const [key, value] of [...params.entries()]) if (!value) params.delete(key);
  return params.toString();
}

function status(state, message, kind = "") {
  state.textContent = message;
  state.className = `state ${kind}`;
}

async function loadPage() {
  const state = document.getElementById("explorerState");
  status(state, "Loading current catalogue page…");
  try {
    const data = await getJson(`/api/artefacts?${queryString()}`);
    const rows = data.rows || [];
    document.getElementById("artefactTable").innerHTML = rows.length ? table([
      {key:"collectionNumber",label:"Collection"},
      {key:"type",label:"Label"},
      {key:"period",label:"Period"},
      {key:"class",label:"Class"},
      {key:"museum",label:"Museum"},
      {key:"municipality",label:"Municipality"},
      {key:"certainty",label:"Certainty"},
      {key:"hasPhoto",label:"Photo",render:row=>row.hasPhoto ? "Yes" : "No"},
    ], rows, "No records match these filters.") : `<p class="empty-cell">No records match these filters.</p>`;
    document.querySelectorAll("#artefactTable tbody tr").forEach((tr, index) => {
      tr.tabIndex = 0;
      const open = () => openDetail(rows[index].artefactKey);
      tr.addEventListener("click", open);
      tr.addEventListener("keydown", event => { if (event.key === "Enter") open(); });
    });
    document.getElementById("pageSummary").textContent = `Showing ${data.start}–${data.end} of ${Number(data.total).toLocaleString()}`;
    document.getElementById("previousPage").disabled = page <= 1;
    document.getElementById("nextPage").disabled = page * pageSize >= data.total;
    status(state, `Loaded page ${page}. The browser received ${rows.length} records, not the full catalogue.`);
  } catch (error) {
    status(state, `Could not load catalogue: ${error.message}`, "error");
  }
}

async function openDetail(key) {
  const panel = document.getElementById("artefactDetail");
  const body = document.getElementById("detailBody");
  panel.hidden = false;
  body.textContent = "Loading artefact detail…";
  try {
    const detail = await getJson(`/api/artefact?key=${encodeURIComponent(key)}`);
    const relations = Object.entries(detail.relations).map(([name,value])=>({name,value:value || "Not recorded"}));
    body.innerHTML = `<h2>${escapeHtml(detail.row.type || detail.row.category || "Unlabelled artefact")}</h2>
      <p class="uri"><strong>URI:</strong> <a href="${escapeHtml(detail.uri)}">${escapeHtml(detail.uri)}</a> <button id="copyArtefactUri">Copy URI</button></p>
      <p><strong>Asserted class:</strong> ${escapeHtml(detail.assertedClass)} · <strong>Metal status:</strong> ${escapeHtml(detail.metalStatus)}</p>
      <h3>Catalogue record</h3><pre>${escapeHtml(JSON.stringify(detail.row,null,2))}</pre>
      <h3>All nine ontology relations</h3><dl class="relation-list">${relations.map(item=>`<dt>${escapeHtml(item.name)}</dt><dd>${escapeHtml(item.value)}</dd>`).join("")}</dl>
      <h3>Asserted and inferred type evidence</h3><p>Asserted: ${escapeHtml(detail.assertedClass)}. Inferred: ${detail.inferredTypes.length ? escapeHtml(detail.inferredTypes.join(", ")) : "No full-corpus individual type export available."}</p>
      <p class="partial-note">${escapeHtml(detail.inferenceNote)}</p>
      <h3>External links</h3>${detail.externalLinks.length ? table([{key:"service",label:"Service"},{key:"identifier",label:"Identifier"},{key:"predicate",label:"Predicate"},{key:"status",label:"Review"}],detail.externalLinks) : "<p>None recorded for the museum or municipality.</p>"}
      <h3>Turtle preview</h3><pre>${escapeHtml(detail.turtle)}</pre>`;
    document.getElementById("copyArtefactUri").addEventListener("click", async()=>{await navigator.clipboard.writeText(detail.uri);});
  } catch (error) {
    body.textContent = `Could not load artefact detail: ${error.message}`;
  }
}

function fillOptions(select, values) {
  select.insertAdjacentHTML("beforeend", values.map(value=>`<option value="${escapeHtml(value)}">${escapeHtml(value)}</option>`).join(""));
}

export async function initExplorer() {
  const stats = await getJson("/api/stats");
  fillOptions(document.getElementById("filterPeriod"),Object.keys(stats.periods));
  fillOptions(document.getElementById("filterClass"),Object.keys(stats.classes));
  fillOptions(document.getElementById("filterMuseum"),stats.museums);
  fillOptions(document.getElementById("filterMunicipality"),stats.municipalities);
  const pairs = [
    ["filterCollection","collection"],["filterPeriod","period"],["filterClass","class"],
    ["filterMuseum","museum"],["filterMunicipality","municipality"],
    ["filterCertainty","certainty"],["filterPhoto","hasPhoto"],["filterMetal","metal"],
  ];
  for (const [id,key] of pairs) {
    document.getElementById(id).addEventListener(id==="filterCollection"?"input":"change",event=>{
      currentFilters[key]=event.target.value;page=1;clearTimeout(debounce);debounce=setTimeout(loadPage,180);
    });
  }
  document.getElementById("previousPage").addEventListener("click",()=>{page=Math.max(1,page-1);loadPage();});
  document.getElementById("nextPage").addEventListener("click",()=>{page+=1;loadPage();});
  document.getElementById("closeDetail").addEventListener("click",()=>{document.getElementById("artefactDetail").hidden=true;});
  await loadPage();
}

export {loadPage};

import {escapeHtml, getJson, table} from "./api.js";

export async function renderLinking(){
  const data=await getJson("/api/linking");
  document.getElementById("verifiedLinks").innerHTML=table([
    {key:"kind",label:"Entity type"},{key:"key",label:"Entity"},
    {key:"local_uri",label:"AADA URI",render:row=>`<span class="uri">${escapeHtml(row.local_uri)}</span>`},
    {key:"external_uri",label:"Target",render:row=>`<a href="${escapeHtml(row.external_uri)}" target="_blank" rel="noopener">${escapeHtml(row.external_uri)}</a>`},
    {key:"predicate",label:"Predicate"},{key:"status",label:"Review"},
  ],data.verified);
  document.getElementById("linkCoverage").innerHTML=table([
    {key:"kind",label:"Type"},{key:"entities",label:"Entities"},
    {key:"linked",label:"Linked"},{key:"unlinked",label:"Unlinked"},
  ],Object.entries(data.coverage).map(([kind,counts])=>({kind,...counts})));
  document.getElementById("linkProblems").innerHTML=`<h3>Unresolved (${data.unresolved.length})</h3>${table([
    {key:"kind",label:"Type"},{key:"label",label:"Label"},{key:"status",label:"Status"},
  ],data.unresolved)}<h3>Rejected (${data.rejected.length})</h3>${table([
    {key:"kind",label:"Type"},{key:"key",label:"Key"},{key:"rationale",label:"Reason"},
  ],data.rejected)}`;
  const seeds=data.reviewLedger.filter(item=>item.service==="Wikidata");
  document.getElementById("linkSeeds").innerHTML=table([
    {key:"kind",label:"Kind"},{key:"key",label:"AADA entity"},
    {key:"identifier",label:"Wikidata ID"},{key:"status",label:"Review"},
    {key:"rationale",label:"Reason"},
    {key:"evidence",label:"Evidence",render:row=>row.evidence?`<a href="${escapeHtml(row.evidence)}" target="_blank" rel="noopener">${escapeHtml(row.evidence)}</a>`:""},
  ],seeds);
  document.getElementById("linkingState").textContent=`Loaded ${data.verified.length} verified links; ${data.unresolved.length} unresolved and ${data.rejected.length} rejected mappings.`;
}

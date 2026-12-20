import {escapeHtml, getJson, metric, table} from "./api.js";

export async function renderCompliance(){
  const state=document.getElementById("complianceState");
  state.textContent="Loading latest audit status…";
  const data=await getJson("/api/requirements");
  document.getElementById("requirementSummary").innerHTML=Object.entries(data.summary).map(([key,value])=>metric(key,value,"Requirements status")).join("");
  document.getElementById("requirementTable").innerHTML=table([
    {key:"id",label:"ID"},{key:"area",label:"Area"},{key:"requirement",label:"Requirement"},
    {key:"implementation",label:"Implementation"},{key:"evidence",label:"Evidence"},
    {key:"status",label:"Status",render:row=>`<span class="status-${row.status.toLowerCase()}">${escapeHtml(row.status)}</span>`},
    {key:"fix_applied",label:"Implementation note"},
  ],data.rows);
  const gaps=data.rows.filter(row=>row.status!=="Done");
  document.getElementById("knownGaps").innerHTML=table([
    {key:"requirement",label:"Requirement"},{key:"status",label:"Status"},
    {key:"fix_applied",label:"Reason / note"},
  ],gaps,"No partial or missing requirements recorded.");
  state.textContent=`Audit generated ${data.completed_utc||"date not recorded"}. Status is read from outputs/audit/requirements_status.json.`;
}

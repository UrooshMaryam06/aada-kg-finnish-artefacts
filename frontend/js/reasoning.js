import {escapeHtml, getJson, metric, table} from "./api.js";

export async function renderReasoning(){
  const state=document.getElementById("reasoningState");
  state.textContent="Loading saved reasoning evidence…";
  const data=await getJson("/api/reasoning");
  const rl=data.owlrl, hermit=data.hermitSample;
  document.getElementById("reasoningSummary").innerHTML=[
    metric("Asserted + schema",Number(rl.asserted).toLocaleString(),"Combined input graph"),
    metric("Inferred",Number(rl.inferred).toLocaleString(),`${rl.seconds.toFixed(1)} seconds recorded`),
    metric("OWL-RL closure",Number(rl.closure).toLocaleString(),"Saved closure evidence"),
    metric("HermiT sample",`${data.hermitSampleExpectations} / ${data.hermitSampleExpected} checks`,"Audited OWL 2 DL expectations"),
  ].join("");
  const chart=document.getElementById("tripleChart");
  const max=Math.max(rl.asserted,rl.inferred);
  chart.innerHTML=[["Asserted + schema",rl.asserted],["Inferred",rl.inferred]].map(([label,count])=>
    `<div class="chart-row"><span>${label}</span><div class="bar-track"><div class="bar" style="width:${count/max*100}%"></div></div><strong>${Number(count).toLocaleString()}</strong></div>`).join("");
  document.getElementById("definedClassDemo").innerHTML=table([
    {key:"class",label:"Defined class"},{key:"members",label:"Full OWL-RL types"},
    {key:"comment",label:"Evidence note"},
  ],Object.entries(rl.classes).map(([name,count])=>({class:name,members:count,comment:["NonMetalArtefact","PhotographedArtefact"].includes(name)?"OWL-RL does not compute complement/cardinality. Use HermiT sample evidence.":name==="FoundAtSiteArtefact"?"Full OWL-RL evidence is not a full OWL 2 DL classification.":"Recorded rule closure."})));
  document.getElementById("cq6Explanation").innerHTML=`<div class="grid two"><div class="callout"><h3>Closed-world query: FILTER NOT EXISTS</h3><p>This selects artefacts with no recorded or inferred metal-type path. That negative query result does not assert OWL class membership in NonMetalArtefact.</p><pre id="closedWorldQuery"></pre></div><div class="callout"><h3>Open-world HermiT</h3><p>Unknown facts do not imply false facts. NonMetalArtefact uses complement, and PhotographedArtefact uses qualified cardinality; use HermiT, not OWL-RL, for those class expressions. Bead remains unclassified absent an axiom.</p><p>Sample classifications: ${Number(hermit.class_counts.NonMetalArtefact).toLocaleString()} NonMetalArtefact and ${Number(hermit.class_counts.PhotographedArtefact).toLocaleString()} PhotographedArtefact.</p><span class="status-partial">${escapeHtml(data.hermitFull.status)}: ${escapeHtml(data.hermitFull.reason)}</span></div></div>`;
  document.getElementById("closedWorldQuery").textContent=data.cq6ClosedWorldSparql;
  const checks=[
    {check:"OWL-RL closure saved",status:rl.inferred>0?"PASS":"FAIL",evidence:`${rl.inferred} inferred triples`},
    {check:"OWL-RL non-reflexive sameAs",status:rl.nonreflexive_sameas===0?"PASS":"FAIL",evidence:String(rl.nonreflexive_sameas)},
    {check:"HermiT sample consistent",status:hermit.consistent?"PASS":"FAIL",evidence:`${hermit.unsatisfiable_named_classes} unsatisfiable named classes`},
    {check:"HermiT sample expectations",status:data.hermitSampleExpectations===data.hermitSampleExpected?"PASS":"FAIL",evidence:`${data.hermitSampleExpectations} / ${data.hermitSampleExpected} recorded in submission audit`},
    {check:"Full-corpus HermiT realization",status:"Partial / Not run",evidence:data.hermitFull.reason},
  ];
  document.getElementById("fixtureTable").innerHTML=table([
    {key:"check",label:"Check"},{key:"status",label:"Status",render:row=>`<span class="${row.status==="PASS"?"status-done":"status-partial"}">${escapeHtml(row.status)}</span>`},
    {key:"evidence",label:"Evidence"},
  ],checks);
  state.textContent="Loaded saved OWL-RL closure metrics and HermiT sample evidence.";
}

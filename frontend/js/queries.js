import {escapeHtml, getJson, table} from "./api.js";

let questions=[];
let selectedQuestion=null;
function state(message,kind=""){
  const node=document.getElementById("queryState");node.textContent=message;node.className=`state ${kind}`;
}

function showCards(){
  const container=document.getElementById("queryCards");
  container.innerHTML=questions.map(question=>`<button class="panel query-card" data-code="${escapeHtml(question.code)}">
    <strong>${escapeHtml(question.code.toUpperCase())}${question.service?` · ${escapeHtml(question.service)}`:""}</strong>
    ${escapeHtml(question.title)}<small>Parity: ${escapeHtml(question.parity)} · ${escapeHtml(question.kind)}</small></button>`).join("");
  container.querySelectorAll("button").forEach(button=>button.addEventListener("click",()=>openQuestion(button.dataset.code)));
}

function parameterFields(question){
  const form=document.getElementById("queryParameters");
  if(question.code==="cq4"){
    form.innerHTML=`<label>Municipality<select name="municipality" id="cqMunicipality"></select></label><button type="submit">Run with municipality</button>`;
    form.hidden=false;
    getJson("/api/stats").then(stats=>{document.getElementById("cqMunicipality").innerHTML=stats.municipalities.map(name=>`<option value="${escapeHtml(name)}">${escapeHtml(name)}</option>`).join("");});
  }else if(question.code==="cq8"){
    form.innerHTML=`${[["minLat","Min latitude","60"],["maxLat","Max latitude","61"],["minLon","Min longitude","21"],["maxLon","Max longitude","25"]].map(([key,label,value])=>`<label>${label}<input name="${key}" type="number" step="any" value="${value}" required></label>`).join("")}<button type="submit">Run with bounds</button>`;
    form.hidden=false;
  }else form.hidden=true;
  form.onsubmit=event=>{event.preventDefault();runSelected(new FormData(form));};
}

function displayRows(result,question){
  const status=document.getElementById("queryExecution");
  const timing=Number.isFinite(result.seconds)?`${result.seconds}s`:"not recorded";
  status.innerHTML=`<div class="result-meta"><span>${escapeHtml(result.source||"cached evidence")}</span><span>${result.live?"Live":"Cached evidence"}</span><span>Time: ${timing}</span><span>Parity: ${escapeHtml(result.parity||question.parity)}</span><span>Recorded: ${escapeHtml(result.timestamp||question.timestamp||"timestamp not recorded")}</span></div>
    ${result.error?`<p class="partial-note">${escapeHtml(result.error)}</p>`:""}`;
  const rows=result.rows||[];
  const fields=result.fields||Object.keys(rows[0]||{});
  document.getElementById("queryResults").innerHTML=`<p><strong>${Number(result.total??rows.length).toLocaleString()}</strong> result rows${result.total>rows.length?` (first ${rows.length} shown; use CSV for full result set)`:""}.</p>
    ${table(fields.map(field=>({key:field,label:field})),rows,"No rows returned.")}
    <p><a id="downloadQueryCsv" href="/api/query/${encodeURIComponent(question.code)}/csv">Download saved CSV evidence</a></p>`;
  const link=document.getElementById("downloadQueryCsv");
  if(result.csvUrl)link.href=result.csvUrl;
}

async function openQuestion(code){
  selectedQuestion=questions.find(item=>item.code===code);
  if(!selectedQuestion)return;
  const question=selectedQuestion;
  document.getElementById("queryDetail").hidden=false;
  document.getElementById("queryBadge").textContent=`${question.code.toUpperCase()}${question.service?` · ${question.service}`:""}`;
  document.getElementById("queryTitle").textContent=question.title;
  document.getElementById("queryDescription").textContent=`Classes: ${question.classes}. Properties: ${question.properties}.`;
  document.getElementById("querySparql").textContent="Loading SPARQL source…";
  parameterFields(question);
  try{
    const data=await getJson(`/api/query/${encodeURIComponent(code)}?engine=graphdb`);
    document.getElementById("querySparql").textContent=data.sparql||"SPARQL source not present.";
    displayRows(data,question);
  }catch(error){document.getElementById("queryExecution").textContent=`Could not load query evidence: ${error.message}`;}
}

async function runSelected(formData=new FormData()){
  if(!selectedQuestion)return;
  const params=new URLSearchParams({engine:"python"});
  if(selectedQuestion.code==="cq4")params.set("municipality",formData.get("municipality")||"Turku");
  if(selectedQuestion.code==="cq8"){
    params.set("bounds",["minLat","maxLat","minLon","maxLon"].map(key=>formData.get(key)||"").join(","));
  }
  const node=document.getElementById("queryExecution");node.textContent="Running query locally…";
  try{
    const result=await getJson(`/api/query/${encodeURIComponent(selectedQuestion.code)}?${params}`);
    displayRows(result,selectedQuestion);
  }catch(error){node.textContent=`Query failed: ${error.message}`;node.className="state error";}
}

export async function renderQueries(){
  state("Loading competency question inventory…");
  questions=await getJson("/api/queries");
  showCards();
  state(`Loaded ${questions.length} SPARQL competency questions. CQ9–CQ11 show saved federated endpoint evidence.`);
  document.getElementById("runPython").onclick=()=>runSelected(new FormData(document.getElementById("queryParameters")));
  document.getElementById("runGraphDB").disabled=true;
  document.getElementById("runGraphDB").title="Live GraphDB preflight failed. Cached evidence is available.";
  document.getElementById("copyQuery").onclick=async()=>navigator.clipboard.writeText(document.getElementById("querySparql").textContent);
  document.getElementById("closeQuery").onclick=()=>{document.getElementById("queryDetail").hidden=true;};
  document.getElementById("runCustom").onclick=async()=>{
    const output=document.getElementById("customOutput");output.textContent="Validating SELECT query…";
    try{
      const response=await fetch("/api/query/custom",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({sparql:document.getElementById("customQuery").value})});
      const data=await response.json();
      if(!response.ok)throw new Error(data.error||`HTTP ${response.status}`);
      output.innerHTML=`<p>${data.rows.length} rows${data.truncated?" (truncated to 100)":""}</p>${table((data.fields||[]).map(field=>({key:field,label:field})),data.rows)}`;
    }catch(error){output.textContent=`Custom query failed: ${error.message}`;}
  };
}

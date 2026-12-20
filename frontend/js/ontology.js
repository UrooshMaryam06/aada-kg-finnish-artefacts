import {escapeHtml, getJson, table} from "./api.js";

export async function renderOntology(){
  const data=await getJson("/api/ontology");
  document.getElementById("ontologyState").textContent=`Loaded ${data.classes.length} named classes, ${data.objectProperties.length} object properties and ${data.datatypeProperties.length} datatype properties from the T-Box.`;
  const diagram=document.getElementById("tboxDiagram");
  diagram.innerHTML=`<img src="${escapeHtml(data.figure)}" alt="Generated proposal T-Box diagram" style="max-width:100%;height:auto">`;
  const children=new Map();
  const childNames=new Set();
  for(const {child,parent} of data.hierarchy){
    if(!children.has(parent))children.set(parent,[]);
    children.get(parent).push(child);
    childNames.add(child);
  }
  const renderNode=(name,trail=new Set())=>{
    if(trail.has(name))return `<li>${escapeHtml(name)}</li>`;
    const nextTrail=new Set(trail);nextTrail.add(name);
    const descendants=children.get(name)||[];
    return `<li>${escapeHtml(name)}${descendants.length?`<ul>${descendants.map(child=>renderNode(child,nextTrail)).join("")}</ul>`:""}</li>`;
  };
  const roots=data.classes.map(item=>item.name).filter(name=>!childNames.has(name));
  document.getElementById("classHierarchy").innerHTML=`<h3>Subclass tree</h3><ul>${roots.map(name=>renderNode(name)).join("")}</ul>`;
  document.getElementById("classAxioms").innerHTML=table([
    {key:"name",label:"Class"},
    {key:"axiom",label:"Recorded description / axiom"},
  ],data.classes);
  document.getElementById("objectProperties").innerHTML=table([
    {key:"name",label:"Property"},{key:"domain",label:"Domain"},
    {key:"range",label:"Range"},{key:"characteristic",label:"Characteristic"},
  ],data.objectProperties);
  document.getElementById("datatypeProperties").innerHTML=table([
    {key:"name",label:"Property"},{key:"domain",label:"Domain"},
    {key:"range",label:"Range"},{key:"parent",label:"Superproperty"},
  ],data.datatypeProperties);
  document.getElementById("vocabularies").innerHTML=`<p><img src="/visualizations/01_tbox.png" alt="Generated T-Box diagram" style="max-width:100%;height:auto"></p>${table([
    {key:"property",label:"AADA property"},{key:"vocabulary",label:"Reused property"},
  ],data.reusedVocabularies)}<h3>Ontology downloads</h3><ul>${data.downloads.map(path=>`<li><a href="${escapeHtml(path)}" download>${escapeHtml(path.split("/").pop())}</a></li>`).join("")}</ul><p>Namespace: <code>${escapeHtml(data.namespace)}</code></p>`;
}

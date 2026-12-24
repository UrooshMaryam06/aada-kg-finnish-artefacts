import {el,route,params,esc,nice,fmt,get,evidence,title,link,section,facts,table,options,paginate,address,dataset} from './app.js';
const names=['Iron Age bronze artefacts','Sites with finds from multiple periods','Museum holdings by period','Artefacts in a municipality','Catalogue photograph references','Material classification','Identifications with certainty 1','Sites within geographic bounds','Linked municipality populations','Linked museum locations','Linked material descriptions'];
async function queries(){
 const n=Number(params.get('cq')||1),s=await evidence('stats');
 if(!Number.isInteger(n)||n<1||n>11)throw Error('Unknown competency question.');
 const code='cq'+String(n).padStart(2,'0');
 let sparql=await get('/evidence/'+code+'.rq',true);
 const num=Number(params.get('page')||1),municipality=params.get('municipality')||'Turku',bounds=params.get('bounds')||'60,61,21,25';
 if(n===4)sparql=sparql.replace('"Turku"',JSON.stringify(municipality));
 if(n===8&&bounds.split(',').length===4&&bounds.split(',').every(x=>x.trim()&&Number.isFinite(Number(x))))sparql=sparql.replace('60.0 61.0 21.0 25.0',bounds.split(',').map(Number).join(' '));
 el.innerHTML=title('Query explorer','Choose a research question and run it against the catalogue, or inspect a saved external result.')+'<form id="queryForm" class="panel"><label>Research question<select id="cq" name="cq">'+names.map((v,i)=>'<option value="'+(i+1)+'" '+(i+1===n?'selected':'')+'>CQ'+(i+1)+' · '+esc(v)+'</option>').join('')+'</select></label><div class="filters">'+(n===4?'<label>Municipality<select name="municipality">'+options(Object.keys(s.municipality).sort(),municipality)+'</select></label>':n===8?'<label>Bounds (min latitude, max latitude, min longitude, max longitude)<input name="bounds" value="'+esc(bounds)+'" required></label>':'')+'<input type="hidden" name="run" value="1"><button id="run">'+(n>8?'Open saved results':'Run query')+'</button></div></form><div id="answer" role="status"></div>'+section('Original SPARQL','<pre>'+esc(sparql)+'</pre>'+link('/evidence/'+code+'.rq','Open query source'))+section('Advanced SPARQL SELECT','<p>Choose the graph to query. The full graph is loaded into this browser on demand. Results are limited to 100 rows and execution to 10 seconds after loading.</p><label>Graph<select id="scope"><option value="sample">Published sample</option><option value="full">Full asserted catalogue</option></select></label><label>Read-only SPARQL<textarea id="custom" rows="5">SELECT DISTINCT ?class WHERE { ?record a ?class } LIMIT 25</textarea></label><button id="customRun">Run SELECT</button><button id="cancelQuery" hidden>Cancel</button><div id="customResult" role="status"></div>');
 const workspace=document.createElement('div');workspace.className='query-workspace';const form=document.querySelector('#queryForm');form.before(workspace);workspace.append(form,document.querySelector('#answer'));document.querySelector('#answer').innerHTML='<h3>Results</h3><p>Select a question and run it to see its results.</p>';
 document.querySelector('#cq').onchange=e=>location.assign('/queries?cq='+e.target.value);
 document.querySelector('#customRun').onclick=custom;
 if(!params.has('run'))return;
 const box=document.querySelector('#answer');box.textContent='Loading results…';
 const btn=document.querySelector('#run');btn.disabled=true;
 try{
   const q=new URLSearchParams({municipality,bounds,page:String(num)});
   let results;
   if(n>8){const all=await evidence(code);results={rows:all.slice((num-1)*100,num*100),total:all.length,source:'Saved project federation result'};}
   else results=await get('/api/query/cq'+n+'?'+q);
   box.innerHTML='<h2>'+fmt(results.total)+' results</h2><p>'+esc(results.source)+(results.seconds!==undefined?' · '+results.seconds.toFixed(3)+' seconds':'')+'</p>'+table(results.rows)+paginate(results.total,100,num,route)+(results.rows.length?'<button id="export">Download this page as CSV</button>':'');
   for(const cell of box.querySelectorAll('td')){const prefix='https://w3id.org/aada-kg/artefact/';if(cell.textContent.startsWith(prefix)){const key=cell.textContent.slice(prefix.length);cell.innerHTML=link('/artefacts/'+encodeURIComponent(key),key);}}
   const exp=document.querySelector('#export');if(exp)exp.onclick=()=>downloadCsv(results.rows,code);
 }catch(e){box.textContent=e.message;}finally{btn.disabled=false;}
}
function downloadCsv(rows,name){
 const safe=x=>{let s=String(x??'');if(/^[=+@\-\t\r]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"';};
 const keys=Object.keys(rows[0]),lines=[keys,...rows.map(r=>keys.map(k=>r[k]))];
 const url=URL.createObjectURL(new Blob([lines.map(r=>r.map(safe).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
async function custom(){
 const b=document.querySelector('#customRun'),out=document.querySelector('#customResult');b.disabled=true;out.textContent='Opening sample graph…';let worker,timer;
 try{
   const scope=document.querySelector('#scope').value,query=document.querySelector('#custom').value,cancel=document.querySelector('#cancelQuery');
   const data=await new Promise((resolve,reject)=>{
     worker=new Worker('/sparql.js',{type:'module'});cancel.hidden=false;cancel.onclick=()=>reject(Error('Query cancelled.'));
     timer=setTimeout(()=>reject(Error('Graph loading timed out. Try the sample graph or retry.')),180000);
     worker.onerror=()=>reject(Error('Could not load the query engine.'));
     worker.onmessage=e=>{
       if(e.data.status){out.textContent=e.data.status;if(e.data.ready){clearTimeout(timer);timer=setTimeout(()=>reject(Error('Query exceeded 10 seconds.')),10000);}return;}
       if(e.data.error)reject(Error(e.data.error));else resolve(e.data);
     };
     worker.postMessage({query,scope});
   });
   out.innerHTML='<p>'+data.rows.length+' displayed'+(data.truncated?' · truncated at 100 rows':'')+'</p>'+table(data.rows);
 }catch(e){out.textContent=e.message;}finally{clearTimeout(timer);worker?.terminate();document.querySelector('#cancelQuery').hidden=true;b.disabled=false;}
}
async function graph(){
 const nodes=await evidence('ontology'),classes=nodes.filter(x=>x.kind==='Class'),props=nodes.filter(x=>x.kind!=='Class');
 el.innerHTML=title('Knowledge graph','Explore the ontology one class at a time. Select a class to see its asserted relationships.')+'<div class="panel"><div class="filters"><label>Focus class<select id="focus">'+options(classes.map(x=>x.name).sort(),'Artefact')+'</select></label><button id="reset">Reset graph</button></div><div class="actions"><button id="zoomIn">Zoom in</button><button id="zoomOut">Zoom out</button><button id="fit">Fit graph</button><button id="full">Full screen</button></div><div id="graph"></div></div>'+section('Class hierarchy',table(classes.map(x=>({Class:x.name,'Asserted parent':x.parent||'See class axiom'}))))+section('Object and datatype properties',table(props.map(x=>({Property:x.name,Kind:x.kind,Domain:x.domain,Range:x.range}))))+section('Ontology downloads',link('/evidence/aada_tbox.owl','OWL schema')+' · '+link('/evidence/aada_tbox.ttl','Turtle schema')+' · '+link('/evidence/aada_sample.ttl','Sample graph'));
 const focus=document.querySelector('#focus');
 function draw(){const c=classes.find(x=>x.name===focus.value),edges=props.filter(x=>x.kind==='ObjectProperty'&&(x.domain===c.name||x.range==='aada:'+c.name)).map(x=>({relation:x.name,peer:x.domain===c.name?x.range.replace('aada:',''):x.domain}));if(!edges.length&&c.parent)edges.push({relation:'subClassOf',peer:c.parent});
   const height=Math.max(140,edges.length*55+45);
   const svg='<svg class="diagram" viewBox="0 0 650 '+height+'" aria-label="Focused ontology relationships"><g><circle cx="105" cy="'+height/2+'" r="34"/><text x="105" y="'+(height/2+4)+'" text-anchor="middle">'+esc(c.name)+'</text></g>'+edges.map((e,i)=>{const y=30+i*55;return '<line x1="145" y1="'+height/2+'" x2="463" y2="'+y+'"/><text x="332" y="'+(y-4)+'">'+esc(e.relation)+'</text><g data-node="'+esc(e.peer)+'"><circle cx="510" cy="'+y+'" r="18"/><text x="535" y="'+(y+5)+'">'+esc(e.peer)+'</text></g>';}).join('')+'</svg>';
   document.querySelector('#graph').innerHTML=svg+'<h3>'+esc(c.name)+'</h3><p>'+esc(c.description)+'</p><div class="actions">'+edges.filter(e=>classes.some(x=>x.name===e.peer)).map(e=>'<button data-node="'+esc(e.peer)+'">'+esc(e.relation+' → '+e.peer)+'</button>').join('')+'</div>'+section('Asserted class axiom','<pre>'+esc(c.axiom)+'</pre>');
   const diagram=document.querySelector('.diagram');diagram.style.touchAction='none';let view=[0,0,650,height],drag=null;
   function update(){diagram.setAttribute('viewBox',view.join(' '));}
   function zoom(f){const w=Math.max(160,Math.min(1300,view[2]*f)),h=w*height/650;view=[view[0]+(view[2]-w)/2,view[1]+(view[3]-h)/2,w,h];update();}
   document.querySelector('#zoomIn').onclick=()=>zoom(.8);document.querySelector('#zoomOut').onclick=()=>zoom(1.25);
   document.querySelector('#fit').onclick=()=>{view=[0,0,650,height];update();};
   diagram.onpointerdown=e=>{if(e.target.closest('[data-node]'))return;drag=[e.clientX,e.clientY,...view];diagram.setPointerCapture(e.pointerId);};
   diagram.onpointermove=e=>{if(!drag)return;const scale=Math.max(view[2]/diagram.clientWidth,view[3]/diagram.clientHeight);view[0]=drag[2]-(e.clientX-drag[0])*scale;view[1]=drag[3]-(e.clientY-drag[1])*scale;update();};
   diagram.onpointerup=diagram.onpointercancel=()=>{drag=null;};
   const full=document.querySelector('#full');full.hidden=!document.fullscreenEnabled;full.onclick=()=>document.fullscreenElement?document.exitFullscreen():document.querySelector('#graph').requestFullscreen();
   for(const b of el.querySelectorAll('[data-node]'))b.onclick=()=>{if(classes.some(x=>x.name===b.dataset.node)){focus.value=b.dataset.node;draw();}};
 }
 const workspace=document.createElement('div');workspace.className='graph-workspace';const panel=el.querySelector('.panel');panel.before(workspace);const aside=document.createElement('aside');workspace.append(panel,aside);for(const d of [...el.children].filter(n=>n.tagName==='DETAILS'))aside.append(d);aside.insertAdjacentHTML('afterbegin','<h3>Query explorer</h3><form action="/queries"><label>Research question<select name="cq">'+names.map((name,i)=>'<option value="'+(i+1)+'">CQ'+(i+1)+' · '+esc(name)+'</option>').join('')+'</select></label><button>Open query</button></form>');
 focus.onchange=draw;document.querySelector('#reset').onclick=()=>{focus.value='Artefact';draw();};draw();
}
async function reasoning(){
 const [owl,h,g]=await Promise.all(['reasoning','hermit','graphdb'].map(evidence));
 el.innerHTML=title('Reasoning','Recorded results from the project’s OWL-RL and HermiT runs.')+'<div class="two"><article class="panel"><h3>OWL-RL · full catalogue</h3>'+facts({'Asserted triples':fmt(owl.asserted),'Added triples':fmt(owl.inferred),'Closure':fmt(owl.closure)})+'</article><article class="panel"><h3>HermiT · sample</h3>'+facts({'Consistent':String(h.consistent),'Class assertions exported':h.class_assertions_exported})+'<p>Full-corpus realization exceeded the workstation time limit.</p></article></div>'+section('Classification evidence',table(Object.keys(owl.classes).map(k=>({Class:k,'Full OWL-RL':owl.classes[k],'HermiT sample':h.class_counts[k]}))),true)+section('GraphDB execution evidence','<p>Recorded preflight: '+esc(g.preflight?.status||'See evidence')+'.</p>'+link('/evidence/graphdb.json','Open recorded execution'))+section('Open-world reasoning','<p>A missing statement leaves its truth unknown. The absence of a material assertion alone does not classify an artefact as non-metal.</p>')+link('/queries?cq=6','Explore material classification →');
}
async function insights(){
 const s=await evidence('stats'),dimensions={period:'Period',class:'Artefact class',material:'Recorded material',museum:'Museum signum',municipality:'Municipality'};
 el.innerHTML=title('Insights','Distributions across the selected catalogue records.')+'<label>Compare by<select id="dimension">'+Object.entries(dimensions).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('')+'</select></label><div id="chart"></div><h2>Original research figures</h2><div id="figures" class="cards"></div>';
 function draw(){const key=document.querySelector('#dimension').value,all=Object.entries(s[key]),top=all.slice(0,12);document.querySelector('#chart').innerHTML='<h2>'+dimensions[key]+'</h2><div class="panel chart">'+top.map(([k,n])=>'<div>'+esc(nice(k))+' · '+fmt(n)+' records<progress max="'+top[0][1]+'" value="'+n+'"></progress></div>').join('')+'</div>'+section('All categories ('+all.length+')',table(all.map(([category,records])=>({category,records}))));}
 document.querySelector('#dimension').onchange=draw;draw();
 const figures=await evidence('figures');document.querySelector('#figures').innerHTML=figures.map(f=>'<a class="card" href="/figures/'+esc(f)+'"><img loading="lazy" width="100%" alt="" src="/figures/'+esc(f)+'"><strong>'+esc(nice(f.slice(3,-4)))+'</strong>'+(f.startsWith('05')?' · sample':'')+'</a>').join('');
}
async function linked(){
 const [verified,review,unresolved,rejected,coverage]=await Promise.all(['verified_links','link_review','unresolved_links','rejected_links','coverage'].map(evidence));
 el.innerHTML=title('Linked data','Reviewed connections between catalogue entities and external authorities.')+'<div class="filters"><label>Find entity<input type="search" id="term"></label><label>Entity type<select id="kind"><option value="">All</option>'+options([...new Set(verified.map(r=>r.kind))],'')+'</select></label></div><div id="links"></div>'+section('Coverage',table(Object.entries(coverage).filter(([,v])=>v&&typeof v==='object').map(([kind,v])=>({kind,...v}))))+section('Review ledger',table(review))+section('Unresolved records',table(unresolved))+section('Rejected records',table(rejected));
 function draw(){const q=document.querySelector('#term').value.trim().toLowerCase(),kind=document.querySelector('#kind').value;const rows=verified.filter(r=>(!kind||r.kind===kind)&&r.key.toLowerCase().includes(q));document.querySelector('#links').innerHTML='<h2>'+rows.length+' verified links</h2><div class="list">'+rows.map(r=>'<article class="card"><h3>'+esc(r.key)+'</h3>'+esc(r.kind+' · '+r.service+' · reviewed '+r.reviewed_date)+'<p><a target="_blank" rel="noopener noreferrer" href="'+esc(r.external_uri)+'">'+esc(r.identifier)+' ↗</a></p></article>').join('')+'</div>';}
 document.querySelector('#term').oninput=draw;document.querySelector('#kind').onchange=draw;draw();
}
async function provenance(){
 const [inventory,audit]=await Promise.all(['provenance','audit'].map(evidence));
 el.innerHTML=title('Data & provenance','Trace catalogue records from the publisher workbooks to the knowledge graph.')+'<p>'+link(dataset,'Original AADA dataset, attribution and usage terms ↗')+'</p>'+section('Workbook inventory',table(inventory),true)+section('Project verification · '+audit.completed_utc,table(audit.rows.map(x=>({ID:x.id,Requirement:x.requirement,Status:x.status,Evidence:x.evidence}))))+'<h2>Source documentation</h2><div class="actions">'+['DATASET_AUDIT','DATA_DICTIONARY','MODELLING_DECISIONS','LIMITATIONS','REFERENCES'].map(k=>link('/evidence/'+k+'.txt',nice(k).toLowerCase())).join('')+'</div>';
}
export async function research(){const handler={'/queries':queries,'/knowledge-graph':graph,'/research/reasoning':reasoning,'/insights':insights,'/research/linked-data':linked,'/data':provenance}[route];if(!handler)throw Error('Page not found.');await handler();}

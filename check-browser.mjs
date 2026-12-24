// Run against a local Chrome instance with remote debugging enabled on port 9433.
import assert from 'node:assert/strict';
const base=process.env.AADA_URL||'http://127.0.0.1:8790';
const targets=await fetch('http://127.0.0.1:9433/json/list').then(r=>r.json());
const ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise(resolve=>ws.onopen=resolve);
let seq=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){pending.get(m.id)?.(m);pending.delete(m.id);}};
async function send(method,params={}){const id=++seq;const p=new Promise(r=>pending.set(id,r));ws.send(JSON.stringify({id,method,params}));const result=await p;if(result.error)throw Error(result.error.message);return result.result;}
const evaluate=async expression=>(await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true})).result.value;
const delay=ms=>new Promise(r=>setTimeout(r,ms));
async function until(expr){for(let i=0;i<150;i++){try{if(await evaluate(expr))return;}catch{}await delay(100);}throw Error('Browser check timed out: '+expr);}
const routes=[
 ['/','Discover Finland'],['/artefacts?period=BronzeAge','Explore artefacts'],['/artefacts/KM_2003_2','Stone arrowhead'],['/map','Interactive map'],['/queries?cq=4&municipality=Turku&run=1','Query explorer'],['/research/reasoning','Reasoning'],['/research/linked-data','Linked data'],['/knowledge-graph','Knowledge graph'],['/insights','Insights'],['/about','About AADA'],['/data','Data & provenance'],['/help','Help & citation']
];
try{
 for(const width of [320,768,1280]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:850,deviceScaleFactor:1,mobile:false});
   for(const [path,heading] of routes){
     await send('Page.navigate',{url:base+path});
     await until('location.href==='+JSON.stringify(base+path)+' && document.querySelector("main h1")?.textContent.startsWith('+JSON.stringify(heading)+')');
     if(path.startsWith('/queries'))await until('document.querySelector("#answer")?.textContent.includes("718 results")');
     if(path==='/map')await until('document.querySelector("#map-view .cluster")');
     if(path==='/insights')await until('document.querySelectorAll("#figures a").length===10');
     if(path==='/knowledge-graph')await until('document.querySelectorAll("[data-node]").length>1');
     assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true,width+'px overflow at '+path);
   }
   console.log(width+'px: '+routes.length+' routes passed');
 }
 await send('Emulation.setDeviceMetricsOverride',{width:320,height:780,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:base+'/'});
 await until('document.querySelector(".period-links")');
 await evaluate('document.querySelector(".global input").value="Stone arrowhead";document.querySelector(".global").requestSubmit()');
 await until('location.pathname==="/artefacts" && document.querySelector(".entry")');
 await evaluate('document.querySelector(".filter-open").click()');
 await until('document.querySelector("dialog[open]")');
 await evaluate('document.querySelector("dialog select[name=period]").value="StoneAge";document.querySelector("dialog .filter-controls button").click()');
 await until('location.search.includes("period=StoneAge") && document.querySelector(".entry")');
 await evaluate('document.querySelector(".entry").click()');
 await until('location.pathname.startsWith("/artefacts/") && document.querySelector("#rdf")');
 assert.match(await evaluate('document.querySelector("main pre").textContent'),/aada:hasPhase/);
 await evaluate(`document.querySelector('.crumb a[href^="/artefacts"]').click()`);
 await until('location.pathname==="/artefacts" && location.search.includes("period=StoneAge") && document.querySelector(".entry")');
 await send('Page.navigate',{url:base+'/map?site_id=uusi%205701'});
 await until('document.querySelector("#site a")');
 await evaluate('document.querySelector("#site a").click()');
 await until('location.pathname==="/artefacts" && location.search.includes("site_id=") && document.querySelector(".entry")');
 console.log('Mobile search, filters, details, return state and site-to-record navigation passed');
 await send('Page.navigate',{url:base+'/queries'});
 await until('document.querySelector("#customRun")');
 await evaluate('document.querySelector("#customRun").click()');
 await until('document.querySelector("#customResult table")');
 console.log('Sample SELECT returned bindings');
 if(process.env.AADA_FULL_GRAPH){
   await evaluate('document.querySelector("#scope").value="full"; document.querySelector("#custom").value="SELECT ?label WHERE { <https://w3id.org/aada-kg/artefact/KM_2003_2> <https://w3id.org/aada-kg/artefactTypeLabel> ?label }"; document.querySelector("#customRun").click()');
   let message='';
   for(let i=0;i<200;i++){
     await delay(1000);message=await evaluate('document.querySelector("#customResult").textContent');
     if(await evaluate('!document.querySelector("#customRun").disabled'))break;
   }
   assert.match(message,/Stone arrowhead/);
   console.log('Full-graph SELECT returned the published record label');
 }
}finally{ws.close();}

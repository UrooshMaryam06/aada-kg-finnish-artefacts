import {research} from './research.js';
import {showMap} from './map.js';
export const el=document.querySelector('#content'), route=location.pathname, params=new URLSearchParams(location.search);
export const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const nice=value=>String(value??'').replace(/([a-z])([A-Z])/g,'$1 $2').replaceAll('_',' ');
export const fmt=n=>Number(n).toLocaleString('en');
export async function get(url,text=false){const r=await fetch(url);if(!r.ok){const message=await r.json().catch(()=>null);throw Error(message?.error||'Could not load this resource ('+r.status+').');}return text?r.text():r.json();}
export const evidence=name=>get('/evidence/'+name+'.json');
export const link=(url,label)=>'<a href="'+esc(url)+'">'+esc(label)+'</a>';
export const title=(heading,description='')=>'<h1>'+esc(heading)+'</h1>'+(description?'<p class="muted">'+esc(description)+'</p>':'');
export const section=(heading,html,open=false)=>'<details '+(open?'open':'')+'><summary>'+esc(heading)+'</summary>'+html+'</details>';
export const facts=obj=>'<dl>'+Object.entries(obj).map(([key,val])=>'<dt>'+esc(nice(key))+'</dt><dd>'+esc(val||'Not recorded')+'</dd>').join('')+'</dl>';
export const table=rows=>{if(!rows.length)return '<p>No records for this selection.</p>';const keys=Object.keys(rows[0]);return '<div class="scroll"><table><thead><tr>'+keys.map(k=>'<th>'+esc(nice(k))+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+keys.map(k=>'<td>'+esc(row[k]??'')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';};
export const options=(values,selected)=>values.map(x=>'<option value="'+esc(x)+'" '+(x===selected?'selected':'')+'>'+esc(nice(x))+'</option>').join('');
export function address(path,changes={},base=params){const p=new URLSearchParams(base);for(const [k,v] of Object.entries(changes)){if(v)p.set(k,v);else p.delete(k);}return path+(p.size?'?'+p:'');}
export function paginate(total,limit,page,path){const pages=Math.ceil(total/limit);return pages>1?'<nav class="actions" aria-label="Result pages">'+(page>1?link(address(path,{page:page-1}),'← Previous'):'')+'<span>Page '+fmt(page)+' of '+fmt(pages)+'</span>'+(page<pages?link(address(path,{page:page+1}),'Next →'):'')+'</nav>':'';}
const repo='https://github.com/UrooshMaryam06/aada-kg-finnish-artefacts';
export const dataset='https://doi.org/10.5281/zenodo.10846809';
const search=(q='')=>'<div class="search"><input type="search" name="q" aria-label="Search records" placeholder="Search by artefact, collection number, site or museum" value="'+esc(q)+'"><button>Search</button></div>';
const countText=n=>fmt(n)+(n===1?' catalogue record':' catalogue records');
const menu=document.querySelector('.mobile');
const nav=document.querySelector('#navigation');
const researchMenu=nav.querySelector('details');
function toggleMenu(open){
 nav.classList.toggle('open',open);
 menu.setAttribute('aria-expanded',String(open));
 if(!open)researchMenu.open=false;
}
if(menu)menu.onclick=()=>toggleMenu(!nav.classList.contains('open'));
document.addEventListener('click',event=>{
 if(menu&&!nav.contains(event.target)&&!menu.contains(event.target))toggleMenu(false);
});
document.addEventListener('keydown',event=>{
 if(menu&&event.key==='Escape')toggleMenu(false);
});
const headerSearch=document.querySelector('.global input');
if(headerSearch && route==='/artefacts'){
 headerSearch.value=params.get('q')||'';
 headerSearch.form.onsubmit=event=>{
   event.preventDefault();
   location.assign(address(route,{q:headerSearch.value.trim(),page:null,batch:null}));
 };
}

async function archivePhotos(){
 const [slots,bounds]=await Promise.all([get('/photos/index.json?v=bronze1'),get('/photos/bounds.json')]);
 return {slots,bounds};
}
function photograph(index,key,label){
 const slot=index.slots[key];
 if(typeof slot==='string'){
   return '<img class="archive-photo" src="/photos/'+encodeURIComponent(slot)+'" alt="'+esc(label)+'">';
 }
 if(!Number.isInteger(slot))return '';
 const [left,top]=index.bounds[slot] || [0,0];
 const x=(slot%8)*256,y=(Math.floor(slot/8)%8)*256;
 return '<svg preserveAspectRatio="xMidYMid meet" class="archive-photo" role="img" aria-label="'+esc(label)+'" viewBox="'+[left,top,256-2*left,256-2*top].join(' ')+'" ><svg width="256" height="256" overflow="hidden" viewBox="'+x+' '+y+' 256 256"><image href="/photos/km-'+Math.floor(slot/64)+'.webp" width="2048" height="2048"/></svg></svg>';
}
async function home(){
 const [s,photos]=await Promise.all([evidence('stats'),archivePhotos()]);
 el.innerHTML='<section class="hero">'+title("Discover Finland’s past.",'Search '+countText(s.total)+' from archaeological sites across Finland.')+'<form action="/artefacts">'+search()+'</form></section><h2>Period Categories</h2><div class="cards">'+['StoneAge','BronzeAge','IronAge'].map(p=>'<a class="card period" href="/artefacts?period='+p+'"><h3>'+nice(p)+'</h3><div class="number">'+fmt(s.period[p])+'</div><small>records</small></a>').join('')+'</div><p class="muted">Counts describe the selected catalogue. They reflect what was recorded and collected.</p><div class="two"><a class="card accent" href="/map"><h3>Explore the map</h3><p>'+fmt(s.sites)+' recorded sites across '+fmt(Object.keys(s.municipality).length)+' municipalities.</p>Open map →</a><div class="panel"><h3>For researchers</h3><div class="actions">'+[["/knowledge-graph","Knowledge graph"],["/queries","Query explorer"],["/research/reasoning","Reasoning"],["/insights","Insights"],["/research/linked-data","Linked data"]].map(x=>link(...x)).join('')+'</div></div></div>';
 el.insertAdjacentHTML('beforeend','<h2>Curated Artefacts</h2><div class="cards">'+ [["KM_347", "Stone adze", "Inkoo"], ["KM_252", "Stone shaft-hole axe", "Inkoo"], ["KM_1228","Stone chisel","Kemiönsaari"]].map(([key,name,place])=>'<a class="card" href="/artefacts/'+encodeURIComponent(key)+'">'+photograph(photos,key,name)+'<h3>'+esc(name)+'</h3><small>'+esc(key)+' · '+esc(place)+'</small></a>').join('')+'</div>');
 const periods=el.querySelector('.cards');periods.classList.add('period-links');
 const map=el.querySelector('a.accent');map.innerHTML='<h3>Explore map</h3><small>Browse find sites</small>';map.className='card period map-entry';periods.append(map);
 const curated=el.lastElementChild,heading=curated.previousElementSibling;periods.after(heading,curated);el.querySelector('.two').classList.add('research-links');
 const intro=document.createElement('div');
 intro.className='home-intro';
 intro.append(el.querySelector('.hero'),periods.previousElementSibling,periods);
 el.prepend(intro);

}
function pageLinks(total,page,batch){
 const current=(page-1)*4+batch, last=Math.ceil(total/6);
 if(last<=1)return '';
 function go(i,label){
   return link(address(route,{page:Math.ceil(i/4),batch:(i-1)%4+1}),label);
 }
 return '<nav class="pages">'+(current>1?go(current-1,'Previous'):'')+
  '<span>'+current+' / '+fmt(last)+'</span>'+(current<last?go(current+1,'Next'):'')+'</nav>';
}
async function explore(){
 const [s,res,photos]=await Promise.all([evidence('stats'),get('/api/artefacts?gallery=1&'+params),archivePhotos()]);
 const active=[...params].filter(([k,v])=>k!=='page'&&k!=='batch'&&v);
 const select=(key,label,values)=>'<label>'+label+'<select name="'+key+'"><option value="">All</option>'+options(values,params.get(key))+'</select></label>';
 const lookup=(key,label)=>'<label>'+label+'<input list="'+key+'-list" name="'+key+'" value="'+esc(params.get(key))+'"><datalist id="'+key+'-list">'+options(Object.keys(s[key]).sort(),'')+'</datalist></label>';
 const batch=Math.min(Math.ceil(res.rows.length/6)||1,Math.max(1,parseInt(params.get('batch'),10)||1));
 const offset=(batch-1)*6;
 // Keep shared archive photographs together after the distinct views.
 const seen=new Set();
 const rank=res.rows.map(row=>{
   const slot=photos.slots[row.artefact_key];
   const priority=slot===undefined?2:seen.has(slot)?1:0;
   seen.add(slot);
   return {row,priority};
 });
 res.rows=rank.sort((a,b)=>a.priority-b.priority).map(item=>item.row);
 const entries=res.rows.slice(offset,offset+6).map(r=>'<a class="card entry" href="/artefacts/'+encodeURIComponent(r.artefact_key)+'?back='+encodeURIComponent(location.search)+'">'+photograph(photos,r.artefact_key,r.type||r.category)+'<strong>'+esc(r.type||r.category)+'</strong><span>'+esc(nice(r.period))+'</span><span>'+esc(r.municipality||'Not recorded')+'</span><small>'+esc(r.museum+' '+r.main+(r.sub?':'+r.sub:''))+'</small></a>').join('');
 el.innerHTML=title('Explore artefacts')+'<form action="/artefacts">'+search(params.get('q')||'')+'<div class="filters">'+select('period','Period',Object.keys(s.period))+select('class','Artefact class',Object.keys(s.class))+lookup('municipality','Municipality')+'</div>'+section('More filters','<div class="filters">'+lookup('museum','Museum')+select('certainty','Identification certainty',['1','2','3'])+select('metal','Metal classification',['Metal','Non-metal','Unclassified'])+'<label>Photograph reference<select name="hasPhoto"><option value="">All</option><option value="true" '+(params.get('hasPhoto')==='true'?'selected':'')+'>Recorded</option><option value="false" '+(params.get('hasPhoto')==='false'?'selected':'')+'>Missing</option></select></label><label>Collection<input name="collection" value="'+esc(params.get('collection'))+'"></label></div>')+(params.get('site_id')?'<input type="hidden" name="site_id" value="'+esc(params.get('site_id'))+'">':'')+'<button>Apply filters</button></form><p class="chips">'+active.map(([k,v])=>link(address(route,{[k]:null,page:null,batch:null}),(k==='q'?'':nice(k)+' · ')+v+' ×')).join(' ')+(active.length?link(route,'Clear all'):'')+'</p><h2>'+countText(res.total)+'</h2><div class="list">'+(entries||'<p>No matching records on this page. '+link(route,'Browse all records')+'</p>')+'</div>'+pageLinks(res.total,res.page,batch);
 for(const card of el.querySelectorAll('.entry')){
   const meta=document.createElement('div');
   meta.className='metadata';
   meta.append(card.querySelector('small'),...card.querySelectorAll('span'));
   card.append(meta);
 }
 const form=el.querySelector('form');
 if(headerSearch)headerSearch.oninput=()=>{form.elements.q.value=headerSearch.value;};
 const controls=document.createElement('div');controls.className='filter-controls';
 for(const child of [...form.children].slice(1))controls.append(child);
 const open=document.createElement('button');open.type='button';open.className='filter-open';open.textContent='Filters ('+active.filter(([k])=>k!=='q').length+')';
 const dialog=document.createElement('dialog');dialog.setAttribute('aria-label','Catalogue filters');
 const close=document.createElement('button');close.type='button';close.textContent='Close filters';close.onclick=()=>dialog.close();
 dialog.append(close);form.append(open,controls,dialog);
 open.onclick=()=>{dialog.append(controls);dialog.showModal();};
 dialog.onclose=()=>{form.insertBefore(controls,dialog);open.focus();};
 dialog.onclick=e=>{if(e.target===dialog)dialog.close();};
 const reset=document.createElement('a');reset.href='/artefacts';reset.textContent='Reset filters';reset.className='filter-reset';controls.append(reset);
 el.querySelector('form').onsubmit=e=>{e.preventDefault();const p=new URLSearchParams([...new FormData(e.target)].map(([k,v])=>[k,v.trim()]).filter(([,v])=>v));location.assign('/artefacts'+(p.size?'?'+p:''));};
}
async function detail(){
 const key=decodeURIComponent(route.slice('/artefacts/'.length));
 const [photos,{row:r},links,prefixes]=await Promise.all([archivePhotos(),get('/api/artefact?key='+encodeURIComponent(key)),evidence('verified_links'),evidence('prefixes')]);
 const back=params.get('back')||'', iri='https://w3id.org/aada-kg/artefact/'+key;
 const ext=links.filter(l=>({municipality:r.municipality,museum:r.museum,material:r.material}[l.kind]===l.key));
 const rel={foundAt:r.site_id,heldBy:r.museum,partOfCollection:r.museum+' '+r.main,hasPhase:r.period,hasSubPeriod:r.subperiods,hasMaterial:r.material,identifiedAs:r.type,locatedInMunicipality:r.municipality,hasPhoto:r.photo_id};
 const rdf=prefixes+'\n\n'+r.turtle;
 el.innerHTML=link('/artefacts'+(back.startsWith('?')?back:''),'← Back to results')+title(r.type||r.category,r.museum+' '+r.main+(r.sub?':'+r.sub:''))+'<button id="share">Copy page link</button><div class="two"><article class="panel"><h3>Catalogue record</h3>'+facts({Period:nice(r.period),Subperiod:r.subperiods,Material:r.material,Municipality:r.municipality,Site:r.site_name,Museum:r.museum,Collection:r.main})+'</article><article class="panel"><h3>Photograph</h3><p>No verified image is available for this record.</p>'+facts({'Catalogue photograph reference':r.photo_id})+'</article></div>'+(r.mapped?'<p>'+link('/map?site_id='+encodeURIComponent(r.site_id),'Show find site on map →')+'</p>':'')+section('Identification and classification',facts({Type:r.type,Subtype:r.subtype,Certainty:r.certainty,'Asserted class':r.class,'Classification from taxonomy':r.metal}))+section('Semantic relationships',facts(rel))+section('Source and provenance',facts({Workbook:r.workbook,Worksheet:r.sheet,Row:r.row,Latitude:r.latitude,Longitude:r.longitude}))+section('RDF preview',facts({IRI:iri})+'<button id="iri">Copy IRI</button><pre>'+esc(rdf)+'</pre><button id="rdf">Copy Turtle</button>')+section('Reviewed external links',ext.length?ext.map(l=>'<p>'+link(l.external_uri,l.key+' · '+l.service+' ↗')+'</p>').join(''):'<p>No reviewed match recorded.</p>');
 const crumb=document.createElement('nav');
 crumb.className='crumb';
 crumb.innerHTML=link('/','Home')+' › '+link('/artefacts'+(back.startsWith('?')?back:''),'Explore')+' › '+esc(key.replaceAll('_',' '));
 el.firstElementChild.replaceWith(crumb);
 const layout=el.querySelector('.two');layout.className='record-layout';
 const photo=layout.lastElementChild;photo.classList.add('record-photo');layout.prepend(photo);
 const image=photograph(photos,key,r.type||r.category);
 if(image)photo.innerHTML=image+'<small>'+link('https://zenodo.org/records/11256533','Verified photograph · '+r.photo_id)+'</small>';
 const record=layout.querySelector('article:not(.record-photo)');
 const groups=[
  ['Period',nice(r.period),'Subperiod',r.subperiods,'M4 5h16v15H4z M4 10h16 M8 3v4 M16 3v4'],
  ['Material',r.material,null,null,'M3 9l5-5h8l5 5-9 12z M3 9h18 M8 9l4 12 4-12'],
  ['Municipality',r.municipality,'Site',r.site_name,'M12 22S4 14 4 10a8 8 0 1 1 16 0c0 4-8 12-8 12 M15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0'],
  ['Museum',r.museum,'Collection',r.main,'M2 8l10-6 10 6H2 M5 11v8 M12 11v8 M19 11v8 M2 21h20'],
  ['Certainty',r.certainty,null,null,'M22 12A10 10 0 1 1 2 12a10 10 0 0 1 20 0 M7 12l3 3 7-7']
 ];
 record.innerHTML=groups.map(([label,value,sub,detail,path])=>
   '<div class="fact"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="'+path+'"/></svg><div><b>'+label+':</b> '+esc(value||'Not recorded')+
   (sub&&detail?'<br>'+sub+': '+esc(detail):'')+'</div></div>').join('');
 const side=document.createElement('aside');side.className='record-side';layout.append(side);
 for(const d of [...el.querySelectorAll('details')]){if(['Semantic relationships','RDF preview'].includes(d.querySelector('summary').textContent)){side.append(d);d.open=true;}}
 const relations=side.querySelector('details');
 const overview={foundAt:r.site_name||r.site_id,heldBy:r.museum,hasPhase:nice(r.period),partOfCollection:r.museum+' '+r.main};
 const summary=document.createElement('section');
 summary.innerHTML='<h3>Semantic relationships</h3>'+Object.entries(overview).map(([key,value])=>'<div>'+key+' <span>→</span> '+esc(value||'Not recorded')+'</div>').join('');
 relations.replaceWith(summary);
 relations.open=false;
 relations.querySelector('summary').textContent='All relationships';
 el.append(relations);
 const extra=document.createElement('div');
 extra.className='extra';
 layout.after(extra);
 for(const item of el.querySelectorAll(':scope > details')){
   extra.append(item);
   item.ontoggle=()=>{if(item.open)for(const sibling of extra.children)if(sibling!==item)sibling.open=false};
 }
 const preview=side.querySelector('pre');
 if(preview){
   preview.textContent=r.turtle;
   preview.parentElement.querySelector('summary').textContent='Data & RDF / Turtle preview';
 }
 for(const [id,value] of [['share',location.origin+route],['iri',iri],['rdf',rdf]])document.getElementById(id).onclick=async e=>{const b=e.currentTarget;try{await navigator.clipboard.writeText(value);b.textContent='Copied';}catch{prompt('Copy this value',value);}};
}
async function info(){
 if(route==='/about'){el.innerHTML=title('About AADA','An archaeological discovery catalogue for Finland’s Stone, Bronze and Iron Ages.')+'<div class="two"><article class="panel"><h3>The collection</h3><p>Explore selected catalogue records from three AADA workbooks. Each record retains its source worksheet and row so you can trace it back.</p>'+link('/data','Read about the data')+'</article><article class="panel"><h3>The project</h3><p>GIKI, AI311 · Fall 2026. Uroosh Maryam, Emaan Fatima and Mazhar Guftar, supervised by Engr. Aneeqa Ramzan.</p>'+link(repo,'Research repository ↗')+'</article></div>';return;}
 const ref=await get('/evidence/REFERENCES.txt',true);
 el.innerHTML=title('Help & citation')+section('How do I find a record?','<p>Search a type, place or collection number. Choose filters and select Apply filters. Open a record for its source row, museum and relationships.</p>',true)+section('What does a missing photograph mean?','<p>Catalogue photograph identifiers can exist even when an image file is unavailable.</p>')+section('How do I cite the dataset?','<p>'+link(dataset,'AADA v1 · publisher citation and licence ↗')+'</p><pre>'+esc(ref)+'</pre>',true);
}
document.body.dataset.page=route.startsWith('/artefacts/')?'detail':route;
for(const a of document.querySelector("#navigation").querySelectorAll('a'))if(a.pathname===route||a.pathname==='/artefacts'&&route.startsWith('/artefacts/'))a.setAttribute('aria-current','page');
async function render(){try{if(route==='/')await home();else if(route==='/artefacts')await explore();else if(route.startsWith('/artefacts/'))await detail();else if(route==='/map')await showMap();else if(['/about','/help'].includes(route))await info();else await research();document.title=(el.querySelector('h1')?.textContent||'Catalogue')+' · AADA';}catch(e){el.innerHTML='<article class="panel error">'+title(e.message==='Artefact not found.'?'Artefact not found':'Unable to open this page',e.message)+'<div class="actions"><button id="retry">Retry</button>'+link('/artefacts','Explore catalogue')+'</div></article>';document.querySelector('#retry').onclick=render;}}
if(!el.dataset.started){
 el.dataset.started='true';
 render();
}
if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(()=>{});

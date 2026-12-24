import {el,params,title,get,evidence,esc,link,fmt,options} from './app.js';
export async function showMap(){
 const [stats,{points},countries]=await Promise.all([evidence('stats'),get('/api/map?'+params),get('/countries.json')]);
 const selected=params.get('site_id');
 el.innerHTML=title('Interactive map','Explore recorded find sites. Select a cluster to zoom in or a site to see its catalogue records.')+'<form class="filters"><label>Municipality or site<input name="q" value="'+esc(params.get('q'))+'"></label><label>Period<select name="period"><option value="">All periods</option>'+options(Object.keys(stats.period),params.get('period'))+'</select></label><button>Find sites</button>'+link('/map','Reset filters')+'</form><div class="actions"><button id="resetMap">Reset view</button>'+link('/queries?cq=8','Search by coordinates')+'</div><p id="site" aria-live="polite"></p><div class="map" id="map-view" aria-label="Archaeological find sites"></div><details><summary>Browse sites as text</summary><div id="sites"></div></details>';
 const siteLink=r=>link('/artefacts?site_id='+encodeURIComponent(r.site_id)+(params.get('period')?'&period='+encodeURIComponent(params.get('period')):''),'View artefacts');
 const items=new Map();
 for(const r of points){const k=r.site_id+'|'+r.latitude+'|'+r.longitude;let item=items.get(k);if(!item){item={...r,count:0,periods:new Set()};items.set(k,item);}item.count+=r.count;item.periods.add(r.period);}
 const sites=[...items.values()];
 const describe=r=>'<strong>'+esc(r.site_name||r.site_id)+'</strong> · '+esc(r.municipality||'Municipality not recorded')+' · '+esc([...r.periods].join(', '))+' · '+fmt(r.count)+' records · '+siteLink(r);
 let listed=0;const listing=document.querySelector('#sites');
 function more(){listing.querySelector('button')?.remove();listing.insertAdjacentHTML('beforeend',sites.slice(listed,listed+30).map(r=>'<p>'+describe(r)+'</p>').join(''));listed+=30;if(listed<sites.length){const b=document.createElement('button');b.textContent='Show more sites';b.onclick=more;listing.append(b);}}
 more();
 const info=document.querySelector('#site');info.textContent=sites.length?fmt(sites.length)+' mapped site locations.':'No mapped sites match these filters.';
 if(!window.L){document.querySelector('#map-view').textContent='Map unavailable. Use the site list below.';listing.parentElement.open=true;document.querySelector('#resetMap').hidden=true;return;}
 const map=L.map('map-view',{preferCanvas:true,minZoom:2,maxZoom:17}).setView([64.7,26],4);
 map.createPane('coastline').style.zIndex=150;
 L.geoJSON(countries,{pane:'coastline',style:f=>({color:'#a9bcbf',weight:1,fillColor:f.properties.name==='Finland'?'#f7f7ee':'#eff3ec',fillOpacity:1}),interactive:false}).addTo(map);
 map.attributionControl.addAttribution('Natural Earth · AADA v1');
 const tiles=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
   attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
   className:'terrain',updateWhenIdle:true
 });
 const layer=L.layerGroup().addTo(map);
 function reset(){if(sites.length&&(selected||params.get('q')))map.fitBounds(L.latLngBounds(sites.map(r=>[+r.latitude,+r.longitude])),{maxZoom:12,padding:[22,22]});else map.setView([64.7,26],4);}
 function draw(){
   layer.clearLayers();const groups=new Map(),bounds=map.getBounds().pad(.08);
   for(const r of sites){const ll=L.latLng(+r.latitude,+r.longitude);if(!bounds.contains(ll))continue;const p=map.project(ll),k=Math.floor(p.x/80)+':'+Math.floor(p.y/80);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(r);}
   for(const group of groups.values()){
     const lat=group.reduce((n,r)=>n+Number(r.latitude),0)/group.length,lon=group.reduce((n,r)=>n+Number(r.longitude),0)/group.length;
     const marker=group.length>1?L.marker([lat,lon],{icon:L.divIcon({className:'cluster '+(group.length>100?'dense':''),html:fmt(group.length),iconSize:[44,44]})}).addTo(layer):L.circleMarker([lat,lon],{radius:Math.min(15,5+Math.log2(group.length)),color:'#fff',weight:1,fillColor:group.length>1?'#0b5563':'#974e29',fillOpacity:.85}).addTo(layer);
     marker.bindTooltip(group.length>1?fmt(group.length)+' locations':esc(group[0].site_name||group[0].site_id));
     marker.on('click',()=>{if(group.length>1&&map.getZoom()<17)map.setView([lat,lon],map.getZoom()+2);else info.innerHTML=group.map(describe).join('<br>');});
   }
 }
 map.on('moveend',draw);
 reset();
 tiles.addTo(map);
 draw();
 document.querySelector('#resetMap').onclick=reset;
 if(selected&&sites.length)info.innerHTML=describe(sites[0]);
}

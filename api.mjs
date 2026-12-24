const fields = ['period','class','museum','municipality','site_id','certainty','metal'];
const predicates = [
  "SELECT artefact_key FROM catalogue WHERE class='BronzeObject' AND period='IronAge'",
  "SELECT site_id, count(DISTINCT period) AS periods FROM catalogue WHERE site_id<>'' GROUP BY site_id HAVING count(DISTINCT period)>1",
  "SELECT museum, period, count(*) AS records FROM catalogue WHERE museum<>'' GROUP BY museum,period",
  "SELECT artefact_key FROM catalogue WHERE site_id IN (SELECT site_id FROM catalogue WHERE site_id<>'' AND municipality<>'' GROUP BY site_id HAVING min(municipality)=? AND min(municipality)=max(municipality))",
  "SELECT artefact_key FROM catalogue WHERE photo_id<>''",
  "SELECT artefact_key, metal AS classification FROM catalogue",
  "SELECT artefact_key FROM catalogue WHERE certainty='1'",
  "SELECT site_id,latitude,longitude FROM (SELECT site_id,min(latitude) AS latitude,min(longitude) AS longitude FROM catalogue WHERE site_id<>'' AND latitude<>'' AND longitude<>'' GROUP BY site_id HAVING min(latitude)=max(latitude) AND min(longitude)=max(longitude)) WHERE CAST(latitude AS REAL) BETWEEN ? AND ? AND CAST(longitude AS REAL) BETWEEN ? AND ?"
];
const json = (data, status=200) => Response.json(data,{status});
const ns='https://w3id.org/aada-kg/';
const segment=value=>encodeURIComponent(value).replace(/[!'()*_~]/g,c=>'%'+c.charCodeAt(0).toString(16).toUpperCase());
function bindings(row,number){
  if(number===2)return {site:ns+'site/'+segment(row.site_id),periodCount:String(row.periods)};
  if(number===3)return {museum:ns+'museum/'+segment(row.museum),period:ns+'period/'+row.period,artefactCount:String(row.records)};
  if(number===8)return {site:ns+'site/'+segment(row.site_id),latitude:row.latitude,longitude:row.longitude};
  const result={artefact:ns+'artefact/'+row.artefact_key};
  if(number===6)result.status=row.classification==='Unclassified'?'Unclassified':'Inferred '+row.classification.toLowerCase();
  return result;
}
export async function api(request, env) {
  const url = new URL(request.url), p = url.searchParams;
  if(request.method!=='GET') return json({error:'Read-only endpoint.'},405);
  const run = async (sql,args=[]) => (await env.DB.prepare(sql).bind(...args).all()).results;
  const page = Number(p.get('page') || 1);
  if(!Number.isSafeInteger(page)||page<1||page>1000000) return json({error:'Invalid page.'},400);
  const path = url.pathname;
  if(path==='/api/artefact'){
    const key=p.get('key')||'';
    const [row]=await run('SELECT catalogue.*, descriptions.turtle, EXISTS(SELECT 1 FROM site_locations s WHERE s.site_id=catalogue.site_id) AS mapped FROM catalogue JOIN descriptions USING(artefact_key) WHERE artefact_key=?',[key]);
    if(!row)return json({error:'Artefact not found.'},404);
    delete row.search_text;
    if(env.AADA_BACKEND_URL){
      const origin=new URL(env.AADA_BACKEND_URL);
      const source=new URL('/api/artefact',origin);
      source.searchParams.set('key',key);
      const response=await fetch(source,{signal:AbortSignal.timeout(8000)});
      if(!response.ok)throw Error('Research API returned '+response.status);
      const record=await response.json();
      if(record.row?.artefact_key!==key)throw Error('Research API returned an inconsistent record');
      return json({...record,row:{...record.row,metal:record.metalStatus,turtle:row.turtle,mapped:row.mapped},source:'AADA research API'});
    }
    return json({row});
  }
  if(path==='/api/artefacts'||path==='/api/map'){
    const where=[], args=[];
    for(const key of fields){
      if(p.get(key)){where.push(key+'=?');args.push(p.get(key));}
    }
    const q=(p.get('q')||'').trim().toLowerCase();
    if(q){
      const exact=q.includes('_') && (await run('SELECT 1 FROM catalogue WHERE artefact_key=?',[q.toUpperCase()])).length;
      where.push(exact?'artefact_key=?':'instr(search_text,?)>0');
      args.push(exact?q.toUpperCase():q);
    }
    if(p.get('collection')){where.push("instr(lower(museum || ' ' || main || ':' || sub),?)>0");args.push(p.get('collection').toLowerCase());}
    if(p.has('hasPhoto')&&p.get('hasPhoto'))where.push(p.get('hasPhoto')==='true'?"photo_id<>''":"photo_id=''");
    if(path==='/api/map'){
      where.push("latitude<>'' AND longitude<>'' AND site_id IN (SELECT site_id FROM site_locations) AND CAST(latitude AS REAL) BETWEEN -90 AND 90 AND CAST(longitude AS REAL) BETWEEN -180 AND 180");
      const points=await run('SELECT site_id,site_name,municipality,period,latitude,longitude,count(*) AS count FROM catalogue WHERE '+where.join(' AND ')+' GROUP BY site_id,site_name,municipality,period,latitude,longitude',args);
      return json({points});
    }
    const condition=where.length?' WHERE '+where.join(' AND '):'';
    const [count]=await run('SELECT count(*) AS total FROM catalogue'+condition,args);
    let ordering='rowid';
    if(p.get('gallery')==='1'){
      const index=await env.ASSETS.fetch(new URL('/photos/index.json',url));
      if(index.ok){
        ordering='artefact_key IN (SELECT key FROM json_each(?)) DESC, rowid';
        args.push(await index.text());
      }
    }
    const rows=await run('SELECT artefact_key,type,category,period,municipality,main,sub,museum FROM catalogue'+condition+' ORDER BY '+ordering+' LIMIT 24 OFFSET ?',[...args,(page-1)*24]);
    return json({rows,total:count.total,page,limit:24});
  }
  const cq=path.match(/^\/api\/query\/cq([1-8])$/);
  if(cq){
    const start=performance.now(), number=Number(cq[1]), args=[];
    if(number===4)args.push(p.get('municipality')||'Turku');
    if(number===8){
      const raw=(p.get('bounds')??'60,61,21,25').split(',');
      const b=raw.map(Number);
      if(raw.some(x=>!x.trim())||b.length!==4||!b.every(Number.isFinite)||b[0]<-90||b[1]>90||b[2]<-180||b[3]>180||b[0]>b[1]||b[2]>b[3])return json({error:'Enter valid minimum and maximum latitude and longitude.'},400);
      args.push(...b);
    }
    const query=predicates[number-1];
    const [count]=await run('SELECT COUNT(*) AS total FROM ('+query+')',args);
    const ordering=[2,3,6,8].includes(number)?'1,2':'1';
    const rows=await run(query+' ORDER BY '+ordering+' LIMIT 100 OFFSET ?',[...args,(page-1)*100]);
    return json({rows:rows.map(row=>bindings(row,number)),total:count.total,page,limit:100,seconds:(performance.now()-start)/1000,source:'Live catalogue SQL'});
  }
  return json({error:'Unknown endpoint.'},404);
}

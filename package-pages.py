"""Package the tested app for Cloudflare Pages' dashboard uploader."""
import hashlib
import json
import sqlite3
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
build = root / "build"
db = sqlite3.connect(build / "catalogue.sqlite")
fields = [r[1] for r in db.execute("PRAGMA table_info(catalogue)")] + ["turtle"]
schema = [
    "CREATE TABLE IF NOT EXISTS catalogue (" + ",".join(f'"{k}" TEXT' + (" PRIMARY KEY" if k == "artefact_key" else "") for k in fields) + ")",
    "CREATE VIEW IF NOT EXISTS descriptions AS SELECT artefact_key,turtle FROM catalogue",
    "CREATE TABLE IF NOT EXISTS site_locations (site_id TEXT PRIMARY KEY) WITHOUT ROWID",
    "CREATE TABLE IF NOT EXISTS import_parts (part INTEGER PRIMARY KEY)"
]
read = db.execute("SELECT c.*,d.turtle FROM catalogue c JOIN descriptions d USING(artefact_key) ORDER BY c.rowid")
parts = []
while rows := read.fetchmany(350):
    parts.append(("catalogue", rows))
sites = list(db.execute("SELECT site_id FROM site_locations ORDER BY site_id"))
parts.append(("site_locations",sites))
app = (root/"api.mjs").read_text(encoding="utf-8").replace("export async function api","async function api")
app += "\n" + (root/"worker.mjs").read_text(encoding="utf-8").replace("import {api} from './api.mjs';","").replace("url.pathname='/index.html';","url.pathname='/';")
bootstrap = r"""
async function initialize(request, env, url){
  if(!env.DB)return new Response('Configure the DB binding and redeploy.',{status:503});
  if(request.method==='GET')return new Response('<!doctype html><title>AADA catalogue import</title><h1>Catalogue import</h1><button>Import verified catalogue</button><pre></pre><script>document.querySelector("button").onclick=async e=>{e.target.disabled=true;const log=document.querySelector("pre");try{for(let i=0;i<PARTS;i++){const r=await fetch(location.pathname+"?part="+i,{method:"POST"});if(!r.ok)throw Error(await r.text());log.textContent="Imported "+(i+1)+" / PARTS batches";}log.textContent+=". Complete."}catch(err){log.textContent=err.message;e.target.disabled=false}}</script>',{headers:{'content-type':'text/html;charset=utf-8','cache-control':'no-store'}});
  if(request.method!=='POST'||request.headers.get('Origin')!==url.origin)return new Response('Invalid import request',{status:403});
  const n=Number(url.searchParams.get('part'));
  if(!Number.isInteger(n)||n<0||n>=PARTS)return new Response('Invalid part',{status:400});
  try{
    if(n===0)await env.DB.batch(SCHEMA.map(sql=>env.DB.prepare(sql)));
    if(await env.DB.prepare('SELECT part FROM import_parts WHERE part=?').bind(n).first())return new Response('Already imported');
    const a=await env.ASSETS.fetch(new URL('/catalogue-import/'+n+'.json',url));
    if(!a.ok)throw Error('Missing bundled records');
    const rows=await a.text(), insert=n===PARTS-1?SITE_INSERT:ROW_INSERT;
    await env.DB.batch([env.DB.prepare(insert).bind(rows),env.DB.prepare('INSERT OR IGNORE INTO import_parts VALUES (?)').bind(n)]);
    return new Response('Imported');
  }catch(e){return new Response(String(e.message),{status:503});}
}
"""
def insert(table, columns):
    return f"INSERT OR IGNORE INTO {table} SELECT " + ",".join(f"json_extract(value,'$[{i}]')" for i in range(len(columns)))+" FROM json_each(?)"

bootstrap=bootstrap.replace("PARTS",str(len(parts))).replace("SCHEMA",json.dumps(schema)).replace("SITE_INSERT",json.dumps(insert("site_locations",["site_id"]))).replace("ROW_INSERT",json.dumps(insert("catalogue",fields)))
modules = ["app.js", "map.js", "research.js", "catalogue.css", "style.css"]
revision = hashlib.sha256(b"".join((root/"public"/name).read_bytes() for name in modules)).hexdigest()[:12]
versioned = {name: revision + "-" + name for name in modules}
for initial in [True,False]:
    name="aada-import.zip" if initial else "aada-production.zip"
    with zipfile.ZipFile(build/name,"w",zipfile.ZIP_DEFLATED) as z:
        for file in (root/"public").rglob("*"):
            if not file.is_file():
                continue
            path = file.relative_to(root/"public").as_posix()
            if path == "index.html" or path in modules:
                source = file.read_text(encoding="utf-8-sig")
                if path in modules:
                    z.write(file,path)
                for asset, target in versioned.items():
                    source = source.replace("/"+asset, "/"+target)
                z.writestr(versioned.get(path,path),source)
            else:
                z.write(file,path)
        js=app
        if initial:
            js=bootstrap+"\n"+js.replace("if(url.pathname.startsWith('/api/'))","if(url.pathname==='/catalogue-setup')return initialize(request,env,url);\n    if(url.pathname.startsWith('/api/'))")
            for i,(_,rows) in enumerate(parts):
                z.writestr(f"catalogue-import/{i}.json",json.dumps(rows,ensure_ascii=False,separators=(",",":")))
        z.writestr("_worker.js",js)
    print(name,(build/name).stat().st_size)

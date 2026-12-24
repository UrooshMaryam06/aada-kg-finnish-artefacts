import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {DatabaseSync} from 'node:sqlite';
import {resolve,extname,sep} from 'node:path';
import worker from './worker.mjs';
const db = new DatabaseSync(new URL('./build/catalogue.sqlite',import.meta.url),{readOnly:true});
const root=resolve('public');
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.ttl':'text/turtle','.owl':'application/rdf+xml','.rq':'text/plain','.txt':'text/plain','.png':'image/png','.wasm':'application/wasm'};
const env={AADA_BACKEND_URL:process.env.AADA_BACKEND_URL,DB:{prepare(sql){return {bind(...args){return {all:()=>({results:db.prepare(sql).all(...args)})};}};}},ASSETS:{async fetch(req){
  const path=resolve(root,'.'+decodeURIComponent(new URL(req.url).pathname));
  if(!path.startsWith(root+sep))return new Response(null,{status:404});
  try{return new Response(await readFile(path),{headers:{'Content-Type':types[extname(path)]||'application/octet-stream'}});}catch{return new Response('Page not found',{status:404});}
}}};
createServer(async(req,res)=>{
  try{
    const response=await worker.fetch(new Request(new URL(req.url,'http://localhost'),{method:req.method}),env);
    res.writeHead(response.status,Object.fromEntries(response.headers));res.end(Buffer.from(await response.arrayBuffer()));
  }catch{res.writeHead(500);res.end('Request failed');}
}).listen(Number(process.env.PORT||8787),'127.0.0.1',()=>console.log('AADA listening on 127.0.0.1:'+(process.env.PORT||8787)));

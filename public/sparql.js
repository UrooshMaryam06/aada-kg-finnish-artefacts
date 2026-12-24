import init,{Store} from './vendor/oxigraph/web.js';
self.onmessage=async({data:{query,scope}})=>{
  let store;
  try{
    const prologue=query.match(/^(?:(?:\s+|#[^\n]*(?:\n|$))|(?:PREFIX\s+[\w-]*:\s*<[^>]+>|BASE\s*<[^>]+>))*/i)[0];
    const select=query.slice(prologue.length);
    if(!/^SELECT\b/i.test(select)||/\b(SERVICE|FROM)\b/i.test(select))throw Error('Use a local read-only SELECT query.');
    const full=scope==='full';
    postMessage({status:full?'Loading the full published graph…':'Loading sample graph…'});
    const [response]=await Promise.all([fetch(full?'/evidence/catalogue.ttl.gz':'/evidence/aada_sample.ttl'),init()]);
    if(!response.ok)throw Error('Graph unavailable.');
    const input=full?new Response(response.body.pipeThrough(new DecompressionStream('gzip'))):response;
    store=new Store();
    store.load(new Uint8Array(await input.arrayBuffer()),{format:'text/turtle'});
    postMessage({status:'Executing SELECT…',ready:true});
    const bindings=store.query(prologue+' SELECT * WHERE { { '+select+'\n } } LIMIT 101');
    const rows=bindings.slice(0,100).map(binding=>Object.fromEntries([...binding].map(([name,term])=>[name,term.value])));
    postMessage({rows,truncated:bindings.length>100});
  }catch(e){postMessage({error:String(e.message||e)});}finally{store?.free();}
};

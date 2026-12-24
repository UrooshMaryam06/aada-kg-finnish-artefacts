import {api} from './api.mjs';
const pageRoute = /^\/(?:|artefacts(?:\/[^/]+)?|map|knowledge-graph|queries|research\/(?:reasoning|linked-data)|insights|about|data|help)$/;
export default {
  async fetch(request,env){
    const url=new URL(request.url);
    if(url.pathname.startsWith('/api/')){
      try{return await api(request,env);}catch(e){console.error(e.message);return Response.json({error:'Catalogue temporarily unavailable. Please retry.'},{status:503});}
    }
    if(pageRoute.test(url.pathname)){
      const record=url.pathname.match(/^\/artefacts\/([^/]+)$/);
      url.pathname='/index.html';
      const page=await env.ASSETS.fetch(new Request(url,request));
      if(record){
        let key;
        try{key=decodeURIComponent(record[1]);}catch{return new Response('Invalid record identifier.',{status:400});}
        try{
          const {results}=await env.DB.prepare('SELECT 1 FROM catalogue WHERE artefact_key=?').bind(key).all();
          if(!results.length)return new Response(page.body,{status:404,headers:page.headers});
        }catch{return new Response('Catalogue temporarily unavailable.',{status:503});}
      }
      return page;
    }
    return env.ASSETS.fetch(new Request(url,request));
  }
};

import {escapeHtml} from "./api.js";
import {renderOverview} from "./overview.js";
import {renderProvenance} from "./provenance.js";
import {initExplorer} from "./explorer.js";
import {renderMap} from "./map.js";
import {renderOntology} from "./ontology.js";
import {renderReasoning} from "./reasoning.js";
import {renderQueries} from "./queries.js";
import {renderLinking} from "./linking.js";
import {renderVisualizations} from "./visualizations.js";
import {renderCompliance} from "./compliance.js";

const renderers={
  overview:renderOverview, provenance:renderProvenance, explorer:initExplorer,
  map:renderMap, ontology:renderOntology, reasoning:renderReasoning,
  queries:renderQueries, linking:renderLinking, visualizations:renderVisualizations,
  compliance:renderCompliance,
};
const loaded=new Set();

async function showPage(){
  const pageId=location.hash.slice(1)||"overview";
  const page=document.getElementById(pageId);
  if(!page||!page.classList.contains("page")){
    history.replaceState(null,"","#overview");
    return showPage();
  }
  document.querySelectorAll(".page").forEach(section=>section.classList.toggle("active",section===page));
  document.querySelectorAll(".sidebar nav a").forEach(link=>{
    if(link.hash===`#${pageId}`)link.setAttribute("aria-current","page");
    else link.removeAttribute("aria-current");
  });
  document.getElementById("currentTitle").textContent=page.dataset.title;
  const descriptionElement=page.querySelector(".page-header p");
  if(descriptionElement)descriptionElement.textContent=page.dataset.description;
  const sourceLink=page.querySelector(".source-link");
  if(sourceLink){
    sourceLink.href=`/api/source/${encodeURIComponent(page.dataset.source)}`;
    sourceLink.target="_blank";
    sourceLink.rel="noopener";
    sourceLink.setAttribute("aria-label",`Open source file for ${page.dataset.title}`);
  }
  document.querySelector(".sidebar").classList.remove("open");
  document.getElementById("menuToggle").setAttribute("aria-expanded","false");
  if(!loaded.has(pageId)){
    try{
      await renderers[pageId]?.();
      loaded.add(pageId);
    }catch(error){
      const state=page.querySelector(".state");
      if(state){state.textContent=`Could not load generated data: ${error.message}`;state.className="state error";}
      else{
        const notice=document.createElement("p");notice.className="state error";notice.textContent=`Could not load data: ${error.message}`;
        page.insertBefore(notice,page.children[1]||null);
      }
      console.error(`Failed to load report page ${pageId}`,error);
    }
  }
}

window.addEventListener("hashchange",showPage);
document.getElementById("themeToggle").addEventListener("click",event=>{
  document.body.classList.toggle("dark");
  event.currentTarget.textContent=document.body.classList.contains("dark")?"Light theme":"Dark theme";
});
document.getElementById("menuToggle").addEventListener("click",event=>{
  const sidebar=document.querySelector(".sidebar");
  const isOpen=sidebar.classList.toggle("open");
  event.currentTarget.setAttribute("aria-expanded",String(isOpen));
});
const toast=document.getElementById("toast");
window.showToast=message=>{toast.textContent=escapeHtml(message);toast.classList.add("visible");setTimeout(()=>toast.classList.remove("visible"),1800);};
showPage();

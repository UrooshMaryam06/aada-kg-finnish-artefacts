import {escapeHtml, getJson, table} from "./api.js";

const colors = {StoneAge:"#245c86",BronzeAge:"#91621d",IronAge:"#3a718e"};
function project(lon,lat) {
  const x = 70 + (lon - 19) / 14 * 500;
  const y = 620 - (lat - 59) / 12 * 550;
  return [x,y];
}

export async function renderMap() {
  const state=document.getElementById("mapState");
  state.textContent="Loading coordinate points…";
  const data=await getJson("/api/map");
  const svg=document.getElementById("mapSvg");
  const border=[[20,60],[21,63],[22,65],[24,67],[26,69],[29,70],[31,69],[30,67],[29,65],[30,63],[28,61],[26,60],[24,59.7],[22,60],[20,60]]
    .map(([lon,lat])=>project(lon,lat).join(",")).join(" ");
  svg.innerHTML=`<polygon points="${border}" fill="var(--surface-muted)" stroke="var(--line)" stroke-width="2"></polygon>
    <text x="12" y="24" fill="var(--muted)" font-size="12">Finland · schematic outline; coordinates use WGS84</text>`;
  const fragment=document.createDocumentFragment();
  for(const point of data.points){
    const [x,y]=project(Number(point.longitude),Number(point.latitude));
    if(!Number.isFinite(x)||!Number.isFinite(y)) continue;
    const circle=document.createElementNS("http://www.w3.org/2000/svg","circle");
    circle.setAttribute("cx",x.toFixed(2));circle.setAttribute("cy",y.toFixed(2));
    circle.setAttribute("r",point.count>1?"2.5":"1.8");
    circle.setAttribute("fill",colors[point.period]||"#245c86");
    circle.setAttribute("opacity",".62");
    circle.setAttribute("aria-label",`${point.siteId||"site"} ${point.period}, ${point.latitude} N ${point.longitude} E`);
    fragment.appendChild(circle);
  }
  svg.appendChild(fragment);
  state.textContent=`${data.points.length.toLocaleString()} recorded site/coordinate/period points plotted.`;
  document.getElementById("boundsForm").addEventListener("submit",async event=>{
    event.preventDefault();
    const values=Array.from(new FormData(event.currentTarget).values());
    const params=new URLSearchParams({engine:"python",bounds:values.join(",")});
    const target=document.getElementById("mapQueryResult");
    target.textContent="Running CQ8…";
    try{
      const result=await getJson(`/api/query/cq8?${params}`);
      target.innerHTML=`<p><strong>${result.total.toLocaleString()} sites</strong> · ${result.seconds}s · ${escapeHtml(result.source)} · parity ${escapeHtml(result.parity)}</p>
        ${result.csvUrl?`<p>Download CQ8 result CSV: <a href="${escapeHtml(result.csvUrl)}">download</a></p>`:""}
        ${table((result.fields||[]).map(field=>({key:field,label:field})),result.rows||[])}`;
    }catch(error){target.textContent=`CQ8 failed: ${error.message}`;}
  });
}

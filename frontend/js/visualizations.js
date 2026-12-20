import {escapeHtml, getJson} from "./api.js";

export async function renderVisualizations(){
  const state=document.getElementById("figuresState");
  state.textContent="Loading generated figure inventory…";
  const figures=await getJson("/api/figures");
  document.getElementById("figureGallery").innerHTML=figures.map(figure=>`<figure class="figure-card">
    <a href="${escapeHtml(figure.url)}" target="_blank"><img loading="lazy" src="${escapeHtml(figure.url)}" alt="${escapeHtml(figure.caption)}"></a>
    <figcaption>${escapeHtml(figure.caption)}</figcaption>
    <div class="figure-actions"><a href="${escapeHtml(figure.url)}" target="_blank">Full size</a><a href="${escapeHtml(figure.download)}" download>Download PNG</a></div>
  </figure>`).join("")||`<p class="state empty">No generated figures were found.</p>`;
  state.textContent=`${figures.length} generated PNG figures loaded from outputs/visualizations.`;
}

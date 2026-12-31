import { panel } from "./planner-ui.js";
export function forecast(history) {
  const dates=[...new Set(history.map(x=>Date.parse(x.day)).filter(Number.isFinite))].sort((a,b)=>a-b);
  if(dates.length<3) return "";
  const gaps=dates.slice(1).map((day,i)=>day-dates[i]).sort((a,b)=>a-b);
  const mid=Math.floor(gaps.length/2);
  return new Date(dates.at(-1)+(gaps[mid]+gaps[gaps.length-1-mid])/2).toISOString().slice(0,10);
}

export function openPlanner(app) {
  const {section,t,node,input,live,notes}=panel(app._hass,app.lang?"Workshop":"Værksted",!app.lang);
  const {tasks,things}=app.data;
  const care=section(t("Næste vedligehold","Next maintenance"));
  node(care,"p",t("Skøn ud fra medianen af intervaller mellem mindst tre udførelser. Følg altid serviceplanen.","Estimated from median gaps between at least three visits. Always follow the service schedule."));
  const estimates=tasks.map(x=>[forecast(x.history),x]).filter(([day])=>day).sort(([a],[b])=>a.localeCompare(b));
  for(const [day,x] of estimates) node(care,"p",[day,app.thing(x.thing)?.name,x.name,x.needs].filter(Boolean).join(" · "));
  if(!estimates.length) node(care,"p",t("Mangler historik.","Not enough history."));
  const parts=section(t("Reservedelslager","Spare parts"));
  for(const x of things) for(const p of x.parts) node(parts,"p",[x.name,p.name,p.number].filter(Boolean).join(" · "));
  const name=input(parts,t("Del","Part"));
  const qty=input(parts,t("På lager","In stock"),1,"number");
  const min=input(parts,t("Minimum","Minimum"),1,"number");
  qty.step=min.step="1";
  notes(parts,t("Gem optælling","Save count"),"fix.stock",()=>name.value.trim() && qty.value && min.value && qty.checkValidity() && min.checkValidity() ?
    name.value.trim()+" · "+qty.value+" / "+min.value+(+qty.value< +min.value?t(" · Bestil "," · Order ")+(+min.value-qty.value):""):"");
  const recall=section(t("Tilbagekaldelser","Recalls"));
  node(recall,"p",t("Kopiér modelnummeret fra en officiel advarsel. Tjek selv serie og år. Ingen automatisk overvågning.","Copy a model from an official notice. Verify series and year. No automatic monitoring."));
  const query=input(recall,t("Modelnummer","Model number"));
  live(recall,()=>things.filter(x=>query.value.trim() && x.model?.toLowerCase().includes(query.value.trim().toLowerCase())).map(x=>[x.name,x.brand,x.model].join(" · ")).join("\n")||t("Intet match i dine ting.","No match among your items."));
  const link=node(recall,"a","EU Safety Gate");
  link.href="https://ec.europa.eu/safety-gate-alerts/screen/webReport";
  link.target="_blank";
  link.rel="noopener noreferrer";
  notes(section(t("Renovering","Renovation")),t("Projekt og næste trin","Project and next step"),"fix.projects");
}

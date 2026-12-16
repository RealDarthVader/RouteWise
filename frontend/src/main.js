import { $, message, api, options } from "./ui.js"
import { planner,history } from "./planner.js"
import { lab } from "./lab.js"

const pages=["Route Planner","Algorithm Comparison","Algorithm Visualizer","Route History"]
window.onunhandledrejection=e=>message(e.reason.message)
$("root").innerHTML=`<header><strong><svg width="34" height="34" viewBox="0 0 36 36"><rect width="36" height="36" rx="10" fill="#087868"/><path d="M10 25h12a4 4 0 0 0 0-8h-8a4 4 0 0 1 0-8h12" stroke="white" stroke-width="3" fill="none"/><circle cx="10" cy="25" r="3" fill="#a8f2d3"/></svg>RouteWise</strong>
<nav>${pages.map((s,i)=>`<button data-page="${i}">${s}</button>`).join("")}</nav><small id="dataset">Loading map…</small></header>
<div id="notice" role="status"></div><main id="view"></main>`
const graph=await api("graph").catch(error=>{
  $("dataset").textContent="Disconnected"
  $("view").textContent="Start the RouteWise API and refresh to load the network."
  throw error
})
$("dataset").innerHTML = `<select aria-label="Choose network" id="network">
  ${options({campus:"Thapar Campus",demo:"Demo / custom map"},graph.diagram?"campus":"demo")}
</select>`
$("network").onchange = e => {
  location.search = "?map=" + e.target.value
}
graph.labels=Object.fromEntries([...graph.nodes].sort((a,b)=>b.category.localeCompare(a.category)).map(n=>[n.id,n.name]))
let stop
function go(i){
  stop?.()
  if(i===1||i===2)stop=lab(graph,i===2)
  message()
  document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("active",+b.dataset.page===i))
  if(i===0)planner(graph)
  if(i===3)history(graph,go)
  window.scrollTo(0,0)
}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>go(+b.dataset.page))
go(0)

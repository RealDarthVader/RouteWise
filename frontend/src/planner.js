import { $, api, esc, message, metres, options } from "./ui.js"
import { roadMap } from "./map.js"

export const blank=()=>({start:"",stops:[],algorithm:"dijkstra",optimization:"nearest_neighbor_2opt",return_to_start:false,average_speed_kmph:20,blocked_edges:[]})
export const trip={input:blank(),result:null,previous:null,name:"Campus delivery"}

// Store only the inputs and a short summary. Reopening validates the plan again.
export function browserHistory(storage, datasetId) {
  const key = "routewise:v1:" + datasetId
  const list = () => JSON.parse(storage.getItem(key) || "[]")
  const write = rows => storage.setItem(key, JSON.stringify(rows))
  return {
    list,
    save(body, result) {
      const route_name = body.route_name.trim()
      if (!route_name) throw Error("Enter a route name before saving.")
      const rows = list()
      if (rows.length >= 50) throw Error("Delete a saved trip first. This browser holds 50 per map.")
      const summary = {
        algorithm: result.algorithm,
        stop_count: result.stop_count,
        final: { distance_m: result.final.distance_m }
      }
      const row = {
        id: crypto.randomUUID(), created_at: new Date().toISOString(),
        route_name, dataset_id: datasetId, request: body.request, result: summary
      }
      write([row, ...rows])
    },
    remove(id) {
      write(list().filter(row => row.id !== id))
    }
  }
}

export function planner(g){
  const s=trip.input
  let closing=false,revision=0
  $("view").innerHTML=`<div class="grid">
  <section class="card stack">
  <div class="spread"><h1>Route planner</h1><button id="reset">Reset</button></div>
  <label>Search locations<input id="filter" type="search" placeholder="Library, hostel, junction…"></label>
  <label>Starting location<select id="start"></select></label>
  <div class="spread"><b>Delivery stops</b><small id="count"></small></div>
  <div id="list"></div>
  <div class="row"><select style="flex:1" id="stop" aria-label="Destination"></select><button id="add">+ Add stop</button></div>
  <label>Shortest path<select id="algorithm">${options({dijkstra:"Dijkstra",astar:"A*"},s.algorithm)}</select></label>
  <label>Delivery order<select id="optimization">${options({original:"Original order",nearest_neighbor:"Nearest Neighbour",nearest_neighbor_2opt:"Nearest Neighbour + 2-opt"},s.optimization)}</select></label>
  <div class="row"><label style="flex:1">Speed (km/h)<input id="speed" type="number" min="1" max="150" step="any" value="${s.average_speed_kmph}"></label>
  <label><input id="back" type="checkbox" ${s.return_to_start?"checked":""}> Return to start</label></div>
  <button class="primary" id="calculate">Optimize route</button>
  <div id="closures"></div></section>
  <div class="stack"><section class="card">
  <div id="map"></div>
  <div class="spread legend"><span style="color:#205ce6">━ Selected route</span><label><input id="original" type="checkbox" checked> ━ Original</label><span style="color:#c42d35">━ Closed</span></div>
  <p id="hint"></p></section><section class="card" id="summary"></section></div></div>`
  const mapState={...s}
  const draw=roadMap(g,mapState,pick,toggle)
  const live=$("calculate")
  function choices(){
    const query=$("filter").value.toLowerCase()
    const matches=Object.fromEntries(Object.entries(g.labels).filter(([id,name])=>!s.stops.includes(id)&&name.toLowerCase().includes(query)))
    $("start").innerHTML=options({"":"Choose or click on map",...(s.start?{[s.start]:g.labels[s.start]}:{}),...matches},s.start)
    delete matches[s.start]
    $("stop").innerHTML=options(matches)
    $("add").disabled=!s.start||!$("stop").value||s.stops.length>=10
  }
  function change(closure=false){
    revision++
    if(closure && trip.result?.final.distance_m!=null)trip.previous=trip.result.final.distance_m
    if(!closure)trip.previous=null
    trip.result=null
    message()
    live.disabled=false
    live.textContent="Optimize route"
    render()
  }
  function pick(id){
    if(!s.start)s.start=id
    else if(id===s.start||s.stops.includes(id))return message("That location is already selected.")
    else if(s.stops.length>=10)return message("Maximum 10 stops.")
    else s.stops.push(id)
    $("filter").value=""
    change()
  }
  function toggle(id){
    const blocked=new Set(s.blocked_edges)
    if(blocked.has(id))blocked.delete(id)
    else blocked.add(id)
    s.blocked_edges=[...blocked]
    change(true)
  }
  function render(){
    choices()
    $("hint").textContent=closing?"Click roads to toggle closures. Two-way roads close both ways.":"Click a location to "+(s.start?"add a stop.":"choose your start.")
    $("count").textContent=s.stops.length+" / 10"
    $("list").innerHTML=s.stops.map((id,i)=>`<div class="stop"><b>${i+1}</b><span>${esc(g.labels[id])}</span>
      <button title="Move up" data-i="${i}" data-m="-1" ${!i?"disabled":""}>↑</button>
      <button title="Move down" data-i="${i}" data-m="1" ${i===s.stops.length-1?"disabled":""}>↓</button>
      <button title="Remove stop" data-i="${i}" data-m="0">×</button></div>`).join("")||"<small>Add up to ten locations on the map or below.</small>"
    $("closures").innerHTML=`<div class="row"><button id="close" class="${closing?"active":""}">${closing?"Done closing roads":"Close roads"} · ${s.blocked_edges.length}</button><button id="clear" ${s.blocked_edges.length?"":"disabled"}>Reopen all</button></div>${s.blocked_edges.map(id=>`<button data-reopen="${esc(id)}">Reopen ${esc(id)}</button>`).join("")}`
    $("close").onclick=()=>{closing=!closing;render()}
    $("clear").onclick=()=>{s.blocked_edges=[];change(true)}
    const r=trip.result
    Object.assign(mapState,s,{closing,path:r?.final.edge_ids,original:$("original").checked?r?.original.edge_ids:[],stops:r?.final.order.slice(1,s.stops.length+1)||s.stops})
    draw()
    const previous=trip.previous
    const comparison=previous==null?"":`<p>Previous route ${metres(previous)} · ${!r?"Recalculate after road changes":r.final.error?"No alternate found":"New route "+metres(r.final.distance_m)+" · Change "+metres(r.final.distance_m-previous)}</p>`
    $("summary").innerHTML=comparison
    if(!r||r.final.error){
      $("summary").innerHTML+=r?`<b>No route found among selected orders</b><p>${esc(r.final.error)}. Try another order or reopen roads.</p>`:"<b>Route summary</b><p>Calculate a route to see distance, time and delivery order.</p>"
      return
    }
    $("summary").innerHTML+=`<h2>Best route found</h2><div class="metrics">
    ${Object.entries({"Original":metres(r.original.distance_m),"Selected":metres(r.final.distance_m),"Saved":metres(r.distance_saved_m)+(r.percentage_saved==null?"":" ("+r.percentage_saved.toFixed(1)+"%)"),"Est. moving time":r.estimated_minutes.toFixed(1)+" min","Deliveries":r.stop_count,"Calculation":r.runtime_ms.toFixed(2)+" ms"}).map(([k,v])=>`<div><small>${k}</small><br><b>${v}</b></div>`).join("")}</div>
    <p>Constant ${s.average_speed_kmph} km/h · Marker numbers follow the selected order.</p>
    ${["original","greedy","improved"].filter(k=>r[k].error).map(k=>`<p>${k} — ${esc(r[k].error)}</p>`).join("")}
    <ol>${r.final.order.map((id,i)=>`<li>${esc(g.labels[id])} <small>${i?"+"+metres(r.final.segments[i-1].distance_m):"Start"}</small></li>`).join("")}</ol>
    <div class="row"><input aria-label="Route name" id="title" maxlength="80" value="${esc(trip.name)}"><button class="primary" id="save">Save route</button><button id="export">Export CSV</button><button id="again">Recalculate</button><button id="discard">Clear route</button></div>`
    $("title").oninput=e=>trip.name=e.target.value
    $("discard").onclick=()=>change()
    $("again").onclick=()=>live.click()
    for(const id of ["save","export"])$(id).onclick=async e=>{
      const button=e.target
      button.disabled=true
      try{
        const body={route_name:trip.name,request:s,dataset_id:g.id}
        if(id==="save" && g.browser_history){
          browserHistory(localStorage,g.id).save(body,r)
          message("Saved in this browser only.")
          return
        }
        await api(id==="save"?"history":"history/export",body)
        message(id==="save"?"Route saved in history.":"CSV exported.")
      }finally{button.disabled=false}
    }
  }
  $("list").onclick=e=>{
    const {i,m}=e.target.dataset
    if(i==null)return
    const [item]=s.stops.splice(+i,1)
    if(+m)s.stops.splice(+i + +m,0,item)
    change()
  }
  $("closures").onclick=e=>{if(e.target.dataset.reopen)toggle(e.target.dataset.reopen)}
  $("filter").oninput=choices
  $("start").onchange=e=>{s.start=e.target.value;$("filter").value="";change()}
  $("add").onclick=()=>pick($("stop").value)
  $("original").onchange=render
  for(const key of ["algorithm","optimization"])$(key).onchange=e=>{s[key]=e.target.value;change()}
  $("speed").oninput=e=>{s.average_speed_kmph=Number(e.target.value);change()}
  $("back").onchange=e=>{s.return_to_start=e.target.checked;change()}
  $("reset").onclick=()=>{Object.assign(trip,{input:blank(),result:null,previous:null,name:"Campus delivery"});message();planner(g)}
  live.onclick=async()=>{
    if(!s.start||!s.stops.length)return message("Choose a start and at least one delivery.")
    const version=++revision
    message()
    live.disabled=true
    live.textContent="Calculating…"
    try{
      const result=await api("routes/optimize",s)
      if(version!==revision||!live.isConnected)return
      trip.result=result
      render()
    }finally{live.disabled=false;live.textContent="Optimize route"}
  }
  render()
}

export async function history(g,go){
  const panel=$("view")
  panel.innerHTML="<h1>Route history</h1><p>Loading…</p>"
  let rows
  try {
    rows=g.browser_history ? browserHistory(localStorage,g.id).list() : await api("history")
  } catch(error) {
    if(panel.querySelector("h1")?.textContent.includes("history"))
      panel.innerHTML="<h1>Route history</h1><p>"+esc(error.message)+"</p>"
    return
  }
  if(!panel.querySelector("h1")?.textContent.includes("history"))return
  const note=g.browser_history
    ? "Saved only in this browser for this map. Clearing site data removes these trips."
    : g.hosted ? "Your 50 most recent routes are linked to this browser. Clearing cookies removes access." : ""
  panel.innerHTML="<h1>Route history</h1><p>"+note+"</p>"+"<div class='stack'>"+(rows.map(r=>`<section class="card spread">
  <div><h2>${esc(r.route_name)}</h2><small>${new Date(r.created_at).toLocaleString()} · ${esc(r.result.stop_count)} stops · ${metres(r.result.final.distance_m)} · ${esc(r.result.algorithm)}</small></div>
  <div class="row"><button data-open="${esc(r.id)}" ${r.dataset_id===g.id?"":"disabled"}>${r.dataset_id===g.id?"Open route":"Different network"}</button><button data-export="${esc(r.id)}">Export CSV</button><button data-delete="${esc(r.id)}">Delete</button></div></section>`).join("")||"<p>No saved routes yet. Calculate and save a trip in the planner.</p>")+"</div>"
  panel.querySelector(".stack").onclick=async e=>{
    const d=e.target.dataset
    const row=rows.find(r=>String(r.id)===(d.open||d.export||d.delete))
    if(!row)return
    if(d.open){
      const result=g.browser_history ? await api("routes/optimize",row.request) : row.result
      if(!e.target.isConnected)return
      Object.assign(trip,{input:row.request,result,name:row.route_name,previous:null})
      go(0)
    }
    if(d.export){
      if(g.browser_history){
        const {route_name,request,dataset_id}=row
        await api("history/export",{route_name,request,dataset_id})
      }else await api("history/"+d.export+"/export")
    }
    if(d.delete&&confirm("Delete this saved route?")){
      if(g.browser_history)browserHistory(localStorage,g.id).remove(row.id)
      else await api("history/"+d.delete,undefined,"DELETE")
      if(e.target.isConnected)history(g,go)
    }
  }
}

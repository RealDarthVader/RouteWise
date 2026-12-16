import { $,esc,api,options,metres,names,message } from "./ui.js"
import { roadMap } from "./map.js"
import { trip } from "./planner.js"

export function lab(g,visual=false){
  const s={start:g.nodes[0].id,stops:[g.diagram?"library":g.nodes[2]?.id||g.nodes.at(-1).id],blocked_edges:[...trip.input.blocked_edges]}
  $("view").innerHTML=`<div class="grid"><section class="card stack">
    <h1>${visual?"Algorithm visualizer":"Algorithm comparison"}</h1>
    <label>Start<select id="from">${options(g.labels,s.start)}</select></label>
    <label>Destination<select id="to">${options(g.labels,s.stops[0])}</select></label>
    ${visual?`<label>Algorithm<select id="method">${options(names,"dijkstra")}</select></label>`:""}
    <label><input type="checkbox" id="closing"> Toggle closures by clicking roads</label>
    <button id="reopen"></button>
    <button class="primary" id="run">${visual?"Load steps":"Compare routes"}</button>
    <div id="controls"></div>
    <p>BFS minimizes hops. Dijkstra and A* minimize metres and should agree on distance. They may choose different equal-cost paths.</p>
    ${g.diagram?"<p>Try Main Entrance to Main Auditorium, then close the road by parking to see the detour.</p>":g.geographic?"":"<p>Try Main Gate to Central Library. The one-hop bypass loops north, while two shorter roads cut straight across.</p>"}
    </section><div class="stack"><section class="card"><div id="map"></div><div id="key"></div></section>
    <section class="card" id="results"></section></div></div>`
  let version=0,timer,selectStart=true
  const draw=roadMap(g,s,id=>{
    $(selectStart?"from":"to").value=id
    selectStart=!selectStart
    reset()
  },id=>{
    s.blocked_edges=s.blocked_edges.includes(id)?s.blocked_edges.filter(e=>e!==id):[...s.blocked_edges,id]
    reset()
  })
  const run=$("run")
  function reset(){
    clearInterval(timer)
    version++
    run.disabled=false
    message()
    s.start=$("from").value
    s.stops=[$("to").value]
    s.path=[]
    s.colors=visual?{[s.stops[0]]:"#843ac3"}:null
    $("reopen").textContent="Clear closures · "+s.blocked_edges.length
    $("controls").innerHTML=""
    $("results").textContent="Choose endpoints and run the search."
    $("key").textContent="Click map locations to alternate start and destination."
    draw()
  }
  for(const key of ["from","to","method"])if($(key))$(key).onchange=reset
  $("closing").onchange=e=>{s.closing=e.target.checked;draw()}
  $("reopen").onclick=()=>{s.blocked_edges=[];reset()}
  run.onclick=async()=>{
    reset()
    const token=version
    const pair={start:s.start,destination:s.stops[0],blocked_edges:s.blocked_edges}
    run.disabled=true
    $("results").textContent="Searching…"
    try{
      if(visual){
        const algorithm=$("method").value
        const r=await api("routes/visualize",{...pair,algorithm})
        if(run.isConnected&&version===token)timer=playback(g,s,draw,r,algorithm)
      }else{
        const plan=trip.input
        const sample=plan.start&&plan.stops.length
          ? {start:plan.start,stops:plan.stops,return_to_start:plan.return_to_start,algorithm:plan.algorithm}
          : g.diagram ? {start:"main_gate",stops:["hostel_d","library","sports_complex"]}
          : {start:g.nodes[0].id,stops:[...new Set([g.nodes.at(-1),g.nodes[2],g.nodes[5]].filter(n=>n&&n!==g.nodes[0]).map(n=>n.id))]}
        const [answers,multi]=await Promise.all([
          api("routes/compare",pair),
          sample.stops.length ? api("routes/optimize",{...sample,blocked_edges:s.blocked_edges}) : null
        ])
        if(run.isConnected&&version===token)comparison(g,s,draw,answers,multi)
      }
    }catch(error){
      if(run.isConnected&&version===token){message(error.message);$("results").textContent="Check inputs and retry."}
    }finally{run.disabled=false}
  }
  reset()
  run.click()
  return ()=>clearInterval(timer)
}

function comparison(g,s,draw,answers,multi){
  const rows=Object.entries(answers)
  const chart=(title,key)=>{
    const max=Math.max(...rows.map(([,r])=>r[key]))||1
    return `<h3>${title}</h3>${rows.map(([id,r])=>`<div class="bar">${names[id]}<i style="width:${100*r[key]/max}%"></i><small>${r[key]?.toFixed(key==="execution_time_ms"?4:key==="distance_m"?1:0)??"—"}</small></div>`).join("")}`
  }
  $("results").innerHTML=`<h2>Single search</h2><p>Click an algorithm to view its route. Timings are single runs, separate from repeated benchmarks.</p>
    <div class="scroll"><table><thead><tr><th>Algorithm</th><th>Objective</th><th>Distance</th><th>Hops</th><th>Visited</th><th>Time (ms)</th><th>Reachable</th></tr></thead>
    <tbody>${rows.map(([id,r])=>`<tr><td><button data-show="${id}">${names[id]}</button></td><td>${id==="bfs"?"Hops":"Distance"}</td><td>${metres(r.distance_m)}</td><td>${r.hops??"—"}</td><td>${r.nodes_visited}</td><td>${r.execution_time_ms.toFixed(4)}</td><td>${r.reachable?"Yes":"No"}</td></tr>`).join("")}</tbody></table></div>
    ${chart("Execution time (ms)","execution_time_ms")}${chart("Nodes visited","nodes_visited")}${chart("Distance (m)","distance_m")}
    <h2>Delivery ordering</h2><p>Uses the planner stops or a sample trip if empty, with the comparison closures.</p>
    ${!multi?"Choose a larger network.":Object.entries({original:"Original",greedy:"Nearest Neighbour",improved:"Nearest Neighbour + 2-opt"}).map(([k,title])=>`<b>${title} · ${metres(multi[k].distance_m)}</b><p>${esc(multi[k].error||multi[k].order.map(id=>g.labels[id]).join(" → "))}</p>`).join("")}`
  const buttons=document.querySelectorAll("[data-show]")
  buttons.forEach(b=>b.onclick=()=>{
    buttons.forEach(other=>other.classList.toggle("active",b===other))
    const id=b.dataset.show
    s.path=answers[id].edge_ids
    $("key").textContent=names[id]+" · "+(answers[id].reachable?metres(answers[id].distance_m):"Unreachable")
    draw()
  })
  buttons[0].click()
}

function playback(g,s,draw,r,id){
  const controls=$("controls")
  controls.innerHTML=`<div class="row"><button id="play">Play</button><button id="pause">Pause</button><button id="step">Step</button><button id="restart">Reset</button></div>
    <label>Animation speed<input type="range" id="speed" min="1" max="15" value="4"></label>
    <p id="position"></p><b>${names[id]}</b>
    <pre>${id==="bfs"?"pop queue head":"pop minimum "+(id==="astar"?"g + h":"g")}
settle node
if goal, reconstruct path
for each open road
  ${id==="bfs"?"enqueue if unseen":"relax if cheaper"}</pre>`
  const palette={Unvisited:"#b4c2ce",Frontier:"#e7b900",Current:"#f97316",Visited:"#3478eb",Path:"#16a34a",Start:"#075e52",Destination:"#843ac3",Blocked:"#dc3434"}
  $("key").innerHTML=Object.entries(palette).map(([label,c])=>`<span style="color:${c}">●</span> ${label} &nbsp;`).join("")
  let index=0,playing=false,last=0
  function show(){
    const e=r.events[index-1]
    const done=index===r.events.length
    const frontier=e?e.frontier:[s.start]
    const colors=Object.fromEntries(g.nodes.map(n=>[n.id,palette.Unvisited]))
    for(const v of r.visited_order.slice(0,index))colors[v]=palette.Visited
    for(const v of frontier)colors[v]=palette.Frontier
    if(e)colors[e.node]=palette.Current
    if(done)for(const v of r.path)colors[v]=palette.Path
    colors[s.start]=palette.Start
    colors[s.stops[0]]=palette.Destination
    s.colors=colors
    s.path=done?r.edge_ids:[]
    draw()
    $("position").textContent=(done?"Finished":playing?"Running":"Paused")+" · "+index+" / "+r.events.length
    $("step").disabled=done
    $("results").innerHTML=`<h2>${names[id]} · Search state</h2><div class="metrics">
      ${Object.entries({"Current node":e?g.labels[e.node]:"—","Visited":index,"Current distance":metres(e?.distance),"Frontier":frontier.length,"Final distance":done?metres(r.distance_m):"Pending"}).map(([k,v])=>`<div><small>${k}</small><br><b>${esc(v)}</b></div>`).join("")}</div>
      <p>${done&&!r.reachable?"Destination unreachable.":"Each step settles one node. Endpoint colours stay fixed."}</p>`
  }
  function advance(){
    index=Math.min(index+1,r.events.length)
    if(index===r.events.length)playing=false
    show()
  }
  $("play").onclick=()=>{if(index===r.events.length)index=0;playing=true;advance()}
  $("pause").onclick=()=>{playing=false;show()}
  $("step").onclick=()=>{playing=false;advance()}
  $("restart").onclick=()=>{index=0;playing=false;show()}
  show()
  return setInterval(()=>{
    if(playing&&controls.isConnected&&performance.now()-last>=1000/+$("speed").value){
      last=performance.now()
      advance()
    }
  },50)
}

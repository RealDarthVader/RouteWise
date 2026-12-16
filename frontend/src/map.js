import { $,esc,message } from "./ui.js"

// Fit x/y metres or a local longitude/latitude projection into SVG units.
export function roadMap(g,state,choose,block){
  const first=g.nodes[0]
  const dx=g.geographic?111195*Math.cos(first.y*Math.PI/180):1
  const dy=g.geographic?-111195:1
  const project=([x,y])=>[(x-first.x)*dx,(y-first.y)*dy]
  const coords=Object.fromEntries(g.nodes.map(n=>[n.id,project([n.x,n.y])]))
  const roads=g.edges.map(e=>({...e,points:e.geometry.length?e.geometry.map(project):[coords[e.source],coords[e.target]]}))
  const byId=new Map(roads.map(e=>[e.id,e]))
  const bounds=points=>{
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1])
    const x=Math.min(...xs),y=Math.min(...ys)
    return [x-108,y-85,Math.max(...xs)-x+216,Math.max(...ys)-y+170]
  }
  const full=bounds(roads.flatMap(e=>e.points).concat(Object.values(coords)))
  let box=full,drag,travelled
  $("map").innerHTML=`<div class="spread"><b>${esc(g.name)} · ${g.geographic?"Road network":"Demo network"}</b>
    <div class="row"><button id="minus" aria-label="Zoom out">−</button><button id="plus" aria-label="Zoom in">+</button><button id="fit">Fit route</button><button id="home">Full map</button></div></div>
    <svg id="canvas" aria-label="Interactive road map"></svg>
    <small>${g.geographic?'<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a> · ':''}Drag to pan · Scroll to zoom · Hover for details</small>`
  const svg=$("canvas")
  const view=()=>svg.setAttribute("viewBox",box.join(" "))
  const local=e=>new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse())
  function zoom(f){
    const [x,y,w,h]=box
    if(w*f<full[2]/12||w*f>full[2]*2)return
    box=[x+w*(1-f)/2,y+h*(1-f)/2,w*f,h*f]
    view()
  }
  $("plus").onclick=()=>zoom(.75)
  $("minus").onclick=()=>zoom(1.333)
  $("home").onclick=()=>{box=full;view()}
  $("fit").onclick=()=>{
    let points=(state.path||[]).flatMap(id=>byId.get(id).points)
    if(!points.length)points=[state.start,...state.stops].filter(Boolean).map(id=>coords[id])
    box=points.length?bounds(points):full
    view()
  }
  svg.onwheel=e=>{e.preventDefault();zoom(e.deltaY>0?1.14:.88)}
  svg.onpointerdown=e=>{drag=[e.clientX,e.clientY,box];travelled=false}
  svg.onpointermove=e=>{
    if(!drag||!e.buttons)return
    const [x,y,[a,b,w,h]]=drag
    const scale=svg.getScreenCTM().a
    if(Math.hypot(x-e.clientX,y-e.clientY)>5)travelled=true
    if(travelled) {
      svg.setPointerCapture(e.pointerId)
      box=[a+(x-e.clientX)/scale,b+(y-e.clientY)/scale,w,h]
      view()
    }
  }
  svg.onpointerup=svg.onpointercancel=()=>drag=null
  svg.onclick=e=>{
    if(travelled)return
    const p=local(e)
    if(state.closing){
      const id=e.target.dataset.road
      return id?block(id):message("Select a road segment to close or reopen it.")
    }
    const distance=id=>Math.hypot(coords[id][0]-p.x,coords[id][1]-p.y)
    const nearest=Object.keys(coords).reduce((a,b)=>distance(a)<distance(b)?a:b)
    if(distance(nearest)>75)return message("Click within 75 m of a mapped location.")
    choose(nearest)
  }
  function draw(){
    const line=(e,color,width,extra="")=>`<polyline points="${e.points.join(" ")}" stroke="${color}" stroke-width="${width}" fill="none" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`
    const route=(ids,color,w)=>(ids||[]).map(id=>line(byId.get(id),color,w)).join("")
    const markers=[],dots=[]
    for(const n of g.nodes){
      const [x,y]=coords[n.id],i=state.stops.indexOf(n.id),start=n.id===state.start
      const pin=start||i>=0,place=n.category==="place"
      const color=state.colors?.[n.id]||(start?"#075e52":pin?"#245ae5":place?"#419485":"#b4c2ce")
      const label=place?`<text y="${pin?46:29}" class="place">${esc(n.name)}</text>`:""
      const item=`<g transform="translate(${x} ${y})"><title>${esc(n.name)} · ${esc(n.id)}</title><circle r="${pin?23:state.colors?13:place?10:6}" fill="${color}" stroke="white" stroke-width="3"/>${pin?`<text y="8" fill="white" font-size="24">${start?"S":i+1}</text>`:""}${label}</g>`
      ;(pin?markers:dots).push(item)
    }
    svg.innerHTML=`<g pointer-events="none">
      ${roads.map(e=>line(e,"#d0ddd9",19)).join("")}
      ${roads.map(e=>line(e,"#fff",14)).join("")}
      ${route(state.original,"#8996ab",13)}${route(state.path,state.colors?"#16a34a":"#2863ef",9)}
      ${route(state.blocked_edges,"#dc3434",12)}
      </g>${roads.map(e=>`<polyline points="${e.points.join(" ")}" data-road="${esc(e.id)}" fill="none" stroke="transparent" stroke-width="23"><title>${esc(e.name)} · ${esc(e.id)} · ${e.distance_m.toFixed(1)} m ${e.oneway?"→ "+esc(g.labels[e.target]):"↔"}</title></polyline>`).join("")}
      <g pointer-events="${state.closing?"none":"auto"}">${dots.join("")}${markers.join("")}</g>`
    svg.classList.toggle("closing",!!state.closing)
    view()
  }
  draw()
  return draw
}

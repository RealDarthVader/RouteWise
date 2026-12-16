export const $ = id => document.getElementById(id)
export const esc = s => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;")
export const metres = n => n == null ? "—" : n.toFixed(1)+" m"
export const names = {dijkstra:"Dijkstra", astar:"A*", bfs:"BFS"}
export function options(items, selected) {
  return Object.entries(items).map(([id,label])=>`<option value="${esc(id)}" ${id===selected?"selected":""}>${esc(label)}</option>`).join("")
}
export function message(text="") {
  $("notice").textContent=text
}
export async function api(path,body,method=body?"POST":"GET"){
  const base=location.port==="5173"?"http://127.0.0.1:8000":""
  const campus=new URLSearchParams(location.search).get("map")!=="demo"
  const r=await fetch(base+(campus?"/thapar":"")+"/api/"+path,{method,headers:{"Content-Type":"application/json"},body:JSON.stringify(body)})
  if(!r.ok) throw Error((await r.json()).detail || "Request failed")
  if(r.headers.get("Content-Type").includes("csv")){
    const a=document.createElement("a")
    a.href=URL.createObjectURL(await r.blob())
    a.download="route.csv"
    a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),2000)
    return
  }
  return r.json()
}

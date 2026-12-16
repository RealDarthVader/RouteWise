import test from "node:test"
import assert from "node:assert/strict"
import { metres,esc,options } from "./src/ui.js"
test("missing and zero differ",()=>{
  assert.equal(metres(null),"—")
  assert.equal(metres(0),"0.0 m")
})
test("escape imported labels",()=>assert.equal(esc('<&">'),"&lt;&amp;&quot;&gt;"))
test("select by ID",()=>assert.match(options({a:"A",b:"B"},"b"),/value="b" selected/))

import {browserHistory} from "./src/planner.js"
test("browser trips persist per map and delete independently",()=>{
  const data=new Map()
  const storage={getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v)}
  const history=browserHistory(storage,"campus")
  const request={start:"main_gate",stops:["library"]}
  const result={algorithm:"astar",stop_count:1,final:{distance_m:300}}
  history.save({route_name:"Library",request},result)
  request.stops.push("extra")
  const [row]=browserHistory(storage,"campus").list()
  assert.deepEqual(row.request.stops,["library"])
  assert.deepEqual(browserHistory(storage,"demo").list(),[])
  assert.throws(()=>history.save({route_name:"  ",request},result))
  history.remove(row.id)
  assert.deepEqual(history.list(),[])
})

import test from "node:test"
import assert from "node:assert/strict"
import { metres,esc,options } from "./src/ui.js"
test("missing and zero differ",()=>{
  assert.equal(metres(null),"—")
  assert.equal(metres(0),"0.0 m")
})
test("escape imported labels",()=>assert.equal(esc('<&">'),"&lt;&amp;&quot;&gt;"))
test("select by ID",()=>assert.match(options({a:"A",b:"B"},"b"),/value="b" selected/))

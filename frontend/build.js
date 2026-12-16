import {cpSync, readdirSync} from "node:fs"
import {execFileSync} from "node:child_process"
for (const file of readdirSync("src").filter(f=>f.endsWith(".js")))
  execFileSync(process.execPath,["--check","src/"+file])
for(const item of ["src","index.html"]) cpSync(item,"dist/"+item,{recursive:true})

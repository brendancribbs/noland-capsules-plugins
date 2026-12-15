import fs from 'node:fs'
import assert from 'node:assert/strict'
const read=n=>JSON.parse(fs.readFileSync(new URL(n+'.json',import.meta.url)))
const cases=read('prompts')
const results=[]
for(const label of ['baseline','updated']){
  const {version,model,rows}=read(label)
  assert.equal(rows.length,20)
  assert.ok(rows.every((r,i)=>r.n===i+1))
  const pos=rows.filter(r=>cases[r.n-1].length>1)
  const neg=rows.filter(r=>cases[r.n-1].length===1)
  assert.equal(pos.length,15)
  assert.equal(neg.length,5)
  const mean=k=>rows.reduce((n,r)=>n+r[k],0)/rows.length
  results.push({version,model,discovered:pos.filter(r=>r.skill!=='none').length,
    invoked:pos.filter(r=>r.ok).length, citationProxy:pos.filter(r=>r.used).length,
    falseActivations:neg.filter(r=>r.skill!=='none'||r.tool!=='none').length,
    tokens:mean('tokens'),wallMs:mean('elapsed'),rpcMs:mean('ms')})
}
console.table(results)

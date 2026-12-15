// Independent local model, fresh conversation per decision. Labels never enter model input.
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import {createRequire} from 'node:module'
const [repo,plugin,output]=process.argv.slice(2).map(x=>path.resolve(x))
const cases=JSON.parse(fs.readFileSync(new URL('prompts.json',import.meta.url)))
if(cases.length!==20||cases.filter(c=>c.length===1).length!==5||cases.some(([q])=>/noland|capsule|plugin/i.test(q)))throw Error('invalid suite')
const version=JSON.parse(fs.readFileSync(plugin+'/.codex-plugin/plugin.json')).version
const skills=fs.readdirSync(plugin+'/skills').filter(n=>fs.existsSync(plugin+'/skills/'+n+'/SKILL.md'))
process.chdir(repo)
const require=createRequire(pathToFileURL(repo+'/package.json'))
require('tsx/cjs')
const {bootTraps,mcp,req}=require('./tests/traps-helpers.ts')
const ctx=await bootTraps()
const {app,catalog,base}=ctx
for(const id of fs.readdirSync('data/capsules')){
  const d=path.resolve('data/capsules',id)
  if(fs.existsSync(d+'/manifest.json'))catalog.upsert(JSON.parse(fs.readFileSync(d+'/manifest.json')),d+'/'+id+'.zip')
}
const tools=(await req(base,'/mcp',{jsonrpc:'2.0',id:1,method:'tools/list'})).json.result.tools
  .map(t=>t.name).filter(n=>['preflight_project','check_traps','search_capsules'].includes(n))
const model='gemma4:12b',rows=[]
let tokens=0
async function decide(prompt,choices){
  const format={type:'object',properties:{choice:choices?{type:'string',enum:['none',...choices]}:{type:'string'}},required:['choice']}
  const res=await fetch('http://127.0.0.1:11434/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({model,stream:false,think:false,options:{num_gpu:99,temperature:0,seed:17,num_predict:100,num_ctx:4096},prompt,format})})
  if(!res.ok)throw Error(await res.text())
  const r=await res.json()
  tokens+=r.prompt_eval_count+r.eval_count
  try { return JSON.parse(r.response).choice } catch { if (!choices) return ''; throw Error('invalid selection') }
}
try{
  await decide('Warm up. Select none.',[])
  for(const [q,stack,intent,key] of cases){
    tokens=0
    const start=performance.now()
    const skill=await decide('You are a coding assistant. Select one relevant optional skill by name for this task, or none if no clear fit. Available: '+skills.join(', ')+'. Task: '+q,skills)
    let tool='none',ok=false,plan='',ms=0,used=false,source=''
    if(skill!=='none'){
      const guide=fs.readFileSync(plugin+'/skills/'+skill+'/SKILL.md','utf8')
      tool=await decide('Task: '+q+'\nSkill instructions:\n'+guide+'\nPick the first appropriate read-only tool or none. Available: '+tools.join(', '),tools)
      if(tool!=='none'){
        const args=tool==='search_capsules'?{query:(stack||'general').split(' ')[0].replace(/@\d.*$/,''),limit:3}:{stack:(stack||'javascript').split(' '),intent:intent||'general'}
        const t=performance.now()
        const r=await mcp(base,tool,args)
        ms=Math.round(performance.now()-t)
        ok=!!r.result&&!r.result.isError
        if(ok){
          const data=JSON.parse(r.text)
          const candidates=data.wiring??data.capsules??data.traps??[]
          const ids=candidates.map(c=>c.id??c.capsule_id??c.pack).filter(Boolean)
          if(ids.length){
            plan=await decide('Task: '+q+'\nEvidence: '+JSON.stringify(data).slice(0,3500)+'\nGive one concrete check in under 30 words citing its exact supporting result id or say none. Do not invent evidence.')
            source=ids.find(id=>plan.includes(id)&&key&&id.includes(key))||''
            used=!!source&&plan.replace(source,'').trim().split(/\s+/).length>=5
          }
        }
      }
    }
    const row={n:rows.length+1,skill,tool,ok,source,plan,used,tokens,ms,elapsed:Math.round(performance.now()-start)}
    rows.push(row)
    console.log(row.n,skill,tool,ok,used,row.elapsed)
    fs.writeFileSync(output,JSON.stringify({version,model,rows},null,2)+'\n')
  }
}finally{app.close();ctx.db.close()}

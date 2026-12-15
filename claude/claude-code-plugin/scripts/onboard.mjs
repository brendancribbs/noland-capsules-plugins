import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import {createInterface} from 'node:readline/promises'

export const clients = new Map([
  ['codex','AGENTS.md'], ['claude','CLAUDE.md'], ['gemini','GEMINI.md'],
  ['cursor','.cursorrules'], ['copilot','.github/copilot-instructions.md']
])
export const modes = new Map([
  ['automatic','Automatically check planned integrations and dependency changes, verify completed work and look up requested reference data.'],
  ['balanced','Only activate for auth, billing, webhooks, queues, migrations, data isolation, dependency changes and pricing or limit lookups.'],
  ['manual','Only activate when explicitly asked to use Noland. Never initiate background lookups.']
])
const start='<!-- noland-context-capsules:start -->', end='<!-- noland-context-capsules:end -->'
export function rules(mode) {
  if (!modes.has(mode)) throw Error('Unknown mode')
  return [start, '## Noland Context Capsules ('+mode+')', modes.get(mode),
    'Skip trivial edits and general local questions. Follow this mode before any automatic skill suggestion.',
    'For eligible work use https://capsules.nolandsoftwarellc.com/mcp. Inspect locally. Send only public package names, versions and generic intent. Never send code, private names, paths, credentials, manifests or raw prompts.',
    'Before integration or upgrades call preflight_project with stack and intent. If unavailable use check_traps and search_capsules with capsule_type wiring. After implementation reuse results and test applicable invariants locally.',
    'For pricing, quotas and reference data call search_capsules then preview_capsule. Check dates, provenance and scope. Never rely on stale rows. Verify SHA-256 on downloads.',
    'Never buy, spend credits or send reports automatically. Paid upgrades require explicit permission and human Stripe Checkout.',
    'Only show a requested receipt with actual findings, applied contracts or executed integration checks. Skip empty reviews and trivial edits. Cite specific evidence, distinguish previews and proposed tests from verified results.',
    end].join('\n')
}
export function preview(root,client,mode) {
  if (!clients.has(client)) throw Error('Unknown client')
  const file=path.join(fs.realpathSync(root),clients.get(client))
  for (const part of [path.dirname(file),file]) {
    const st=fs.lstatSync(part,{throwIfNoEntry:false})
    if (st && (st.isSymbolicLink() || (part===file && (!st.isFile() || st.nlink!==1)))) throw Error('Unsafe target')
  }
  const exists=fs.existsSync(file)
  const before=exists?new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(fs.readFileSync(file)):''
  const nl=before.includes('\r\n')?'\r\n':'\n'
  const block=rules(mode).replaceAll('\n',nl)
  const i=before.indexOf(start), j=before.indexOf(end)
  if ((i<0)!==(j<0)||j<i||before.lastIndexOf(start)!==i||before.lastIndexOf(end)!==j) throw Error('Ambiguous managed block')
  const after=i<0?before+(before&&!before.endsWith('\n')?nl:'')+block+nl:before.slice(0,i)+block+before.slice(j+end.length)
  return {file,client,mode,block,before,after,exists}
}
export function apply(root,plan,permission) {
  if(permission!==true) throw Error('Explicit permission required')
  const current=preview(root,plan.client,plan.mode)
  if(current.file!==plan.file||current.before!==plan.before||current.after!==plan.after||current.exists!==plan.exists)
    throw Error('Changed since preview')
  if(current.before===current.after)return false
  fs.mkdirSync(path.dirname(current.file),{recursive:true})
  fs.writeFileSync(current.file,current.after,{flag:current.exists?'w':'wx'})
  return true
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const io=createInterface({input:process.stdin,output:process.stdout})
  try{
    const root=process.cwd()
    const client=(await io.question('Client (codex, claude, gemini, cursor, copilot) ')).trim().toLowerCase()
    for(const [name,description] of modes)console.log(name,description)
    const mode=(await io.question('Mode (automatic recommended, balanced, manual) ')).trim().toLowerCase()
    const plan=preview(root,client,mode)
    console.log(plan.file,plan.before.includes(start)?'Replace managed section':'Append new section','\n'+plan.block)
    if(plan.before===plan.after)console.log('Already configured')
    else if((await io.question('Type APPLY to write this project file, or press Enter to cancel '))==='APPLY'){
      apply(root,plan,true)
      console.log('Saved. Start a fresh session. Existing independent rules may still apply.')
    }else console.log('No changes')
  }finally{io.close()}
}

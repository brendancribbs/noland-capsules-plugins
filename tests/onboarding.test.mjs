import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import {apply,preview,clients,modes} from '../scripts/onboard.mjs'
import {receipt} from '../scripts/receipt.mjs'
const temp=()=>fs.mkdtempSync(path.join(os.tmpdir(),'noland-v2-'))
for(const [client,name] of clients) test(client+' consent, update and idempotence',()=>{
  const root=temp(),file=path.join(root,name)
  const p=preview(root,client,'automatic')
  assert.equal(fs.existsSync(file),false)
  assert.throws(()=>apply(root,p,'yes'))
  assert.equal(fs.existsSync(file),false)
  assert.ok(apply(root,p,true))
  fs.writeFileSync(file,'existing\r\n')
  for(const mode of modes.keys()){
    const v=preview(root,client,mode)
    assert.match(v.block,/preflight_project/)
    assert.ok(v.block.includes(modes.get(mode)))
    assert.ok(apply(root,v,true))
    assert.equal(apply(root,preview(root,client,mode),true),false)
    const s=fs.readFileSync(file,'utf8')
    assert.ok(s.startsWith('existing\r\n'))
    assert.equal(s.split('capsules:start').length,2)
    assert.doesNotMatch(s,/(?<!\r)\n/)
  }
})
test('reject changed files, unknown options and broken markers',()=>{
  const root=temp(),p=preview(root,'codex','manual')
  assert.throws(()=>preview(root,'../test','manual'))
  assert.throws(()=>preview(root,'codex','unknown'))
  fs.writeFileSync(p.file,'edited')
  assert.throws(()=>apply(root,p,true))
  fs.writeFileSync(p.file,'<!-- noland-context-capsules:start -->')
  assert.throws(()=>preview(root,'codex','manual'))
})
test('receipt suppresses empty runs and counts only evidence',()=>{
  const data={requested:true,dependencies:['a','a'],contracts:[{id:'w',previewOnly:true,applied:true,invariant:'x'}],checks:[],findings:[]}
  assert.equal(receipt(data),'')
  data.checks.push({id:'retry',passed:true,integration:true,evidence:'test log'})
  assert.equal(receipt(data),'')
  data.findings.push({id:'dup',evidence:'duplicate write',retest:'retry'})
  assert.match(receipt(data),/0 fixes confirmed/)
  data.checks[0].executed=true
  data.contracts[0].previewOnly=false
  assert.match(receipt(data),/1 dependencies checked · 1 contracts applied · 1 findings · 1 fixes confirmed · 1 integration checks passed/)
  assert.equal(receipt({...data,trivial:true}),'')
  assert.equal(receipt({...data,requested:false}),'')
})
test('both packages include the same three skills and coverage; claude plugin is directory-compliant without scripts',()=>{
  const root=new URL('../',import.meta.url)
  const read=file=>fs.readFileSync(new URL(file,root),'utf8').replaceAll('\r','')
  const names=['lookup-verified-pricing-and-limits','preflight-stack-integrations','verify-integration-code']
  for(const [base,manifest,hasScripts] of [['codex/plugin','.codex-plugin/plugin.json',true],['claude/claude-code-plugin','.claude-plugin/plugin.json',false]]){
    const parsed=JSON.parse(read(base+'/'+manifest))
    assert.equal(parsed.version,'2.0.0')
    const skills=fs.readdirSync(new URL(base+'/skills/',root)).filter(n=>fs.existsSync(new URL(base+'/skills/'+n+'/SKILL.md',root)))
    assert.deepEqual(skills.sort(),names)
    for(const n of names){
      const file='skills/'+n+'/SKILL.md'
      const content=read(base+'/'+file)
      assert.ok(content.includes('name: '+n+'\n'))
      assert.equal(content,read('codex/plugin/'+file))
    }
    if(hasScripts){
      for(const name of ['onboard','receipt']){
        const file='scripts/'+name+'.mjs'
        assert.equal(read(base+'/'+file),read(file))
      }
    }else{
      assert.equal(fs.existsSync(new URL(base+'/scripts',root)),false)
      assert.equal(parsed.privacyPolicyUrl,'https://capsules.nolandsoftwarellc.com/privacy')
      const iconPath=new URL(base+'/.claude-plugin/icon.png',root)
      assert.equal(fs.existsSync(iconPath),true)
      const iconBuf=fs.readFileSync(iconPath)
      assert.ok(iconBuf.length>0 && iconBuf.length<2*1024*1024)
      assert.deepEqual([...iconBuf.subarray(0,8)],[0x89,0x50,0x4e,0x47,0x0d,0x0a,0x1a,0x0a])
    }
    assert.equal(new Set(read(base+'/wiring-index.md').match(/^[-] wire-[a-z0-9-]+/gm)).size,42)
  }
})
test('reject symlinked project instruction folders',()=>{
  const root=temp()
  fs.symlinkSync(temp(),path.join(root,'.github'),'junction')
  assert.throws(()=>preview(root,'copilot','automatic'),/Unsafe target/)
})

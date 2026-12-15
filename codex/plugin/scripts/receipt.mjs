// Local evidence only. Never send this object to MCP.
export function receipt({requested=false,trivial=false,dependencies=[],contracts=[],findings=[],checks=[]}={}){
  if(!requested||trivial)return ''
  const unique=items=>[...new Set(items.filter(v=>typeof v==='string'&&v.trim()))]
  const evidence=v=>typeof v==='string'&&!!v.trim()
  const read=unique(contracts.filter(c=>c.applied===true&&evidence(c.invariant)&&!c.previewOnly).map(c=>c.id))
  const issues=unique(findings.filter(f=>evidence(f.evidence)).map(f=>f.id))
  const passed=unique(checks.filter(c=>c.integration===true&&c.executed===true&&c.passed===true&&evidence(c.evidence)).map(c=>c.id))
  const fixed=unique(findings.filter(f=>issues.includes(f.id)&&evidence(f.evidence)&&passed.includes(f.retest)).map(f=>f.id))
  if(!read.length&&!issues.length&&!passed.length)return ''
  const refs=unique([...issues,...read,...passed])
  return 'Noland verification · '+unique(dependencies).length+' dependencies checked · '+read.length+
    ' contracts applied · '+issues.length+' findings · '+fixed.length+' fixes confirmed · '+passed.length+
    ' integration checks passed · '+refs.slice(0,3).join(', ')+(refs.length>3?' …':'')
}

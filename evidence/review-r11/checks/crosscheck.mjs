// Independent count and arithmetic check. Python also checks lexical validity, limits and custody.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const file = path => readFileSync(new URL(path,import.meta.url),'utf8')
const obj = path => JSON.parse(file(path))
const rows = path => file(path).trimEnd().split('\n').map(line=>JSON.parse(line))
const hash = data => createHash('sha256').update(JSON.stringify(data)+'\n').digest('hex')
const base = '../../review-r07/checks/example/run/'
const p = rows(base+'predictions.jsonl').map(x=>x.cost)
const t = obj(base+'controls.json')
const l = obj(base+'lessons.json')
const c = obj(base+'case.json')
const fixed = [...p,...t.setup,...t.trials.map(x=>x.cost),l.team.filing_cost,l.solo.filing_cost,...l.shared,...c.setup]
const early = {...p[0],input_tokens:p[0].input_tokens+1}
const pool = obj(base+'plan.json').prediction_pool
assert.ok(2*(early.input_tokens+early.output_tokens)>pool.tokens)
const live = obj('observed/live.json').runs
const measured = obj('observed/measured.json').runs
const stops = rows('example-interruptions.jsonl')
const index = new Map(stops.map(s=>[s.run,s]))
assert.equal(stops.length,4)
assert.equal(index.size,4)
assert.equal(stops[0].proposal,null)
assert.equal(stops[0].last,'plan')
assert.equal(live.length,4)
assert.equal(measured.length,4)
const charges=[early]
const decisions=[]
const arms=['team','solo','none']
const count=(xs,field)=>xs.reduce((s,x)=>s+x[field],0)
let catches=null
for (let i=0;i<live.length;i++) {
  const r=live[i], m=measured[i]
  assert.equal(r.run,m.run)
  assert.equal(m.input_sha256,hash(r))
  assert.deepEqual(r.chosen.map(hash),r.chosen_digests)
  assert.deepEqual(r.timed.map(hash),r.timed_digests)
  const n=Math.min(r.timed.length,r.chosen.length)
  const usage=r.meters.map(x=>x.cost)
  const amount=count(usage,'input_tokens')+count(usage,'output_tokens')
  charges.push(...fixed,...usage)
  for(let j=0;j<n;j++) {
    const arm=arms[(j+Math.floor(j/3))%3]
    const id=arm+'-r'+Math.floor(j/3)
    const d=r.chosen[j],o=r.timed[j]
    assert.equal(o.slot,id)
    assert.equal(o.run,r.run)
    assert.equal(o.decision_sha256,hash(d))
    assert.equal(d.arm,arm)
    assert.equal(d.cost.id,id)
    assert.deepEqual(usage[j],d.cost)
    assert.equal(!!o.body,d.evidence_bytes>0)
    assert.equal(o.stop,null)
    if (d.released) {
      const menu=['implicit','explicit','decoy']
      assert.equal(menu[(d.option_index+Math.floor(j/3))%3],d.selected)
    } else assert.equal(d.selected,null)
  }
  const costs=arms.map(a=>usage.filter(x=>x.id.startsWith(a+'-')).reduce((s,x)=>s+x.input_tokens+x.output_tokens,0))
  decisions.push([n,count(usage,'calls'),amount,count(r.meters,'bytes'),
    m.trace.filter(x=>x.startsWith('build_')).length,m.trace.filter(x=>!x.startsWith('build_')).length])
  if (n!==9) {
    const stop=index.get(r.run)
    assert.equal(stop.last,'case')
    assert.equal(stop.slots.length,n)
    assert.equal(stop.exposure.known_bytes,count(r.meters,'bytes'))
    assert.equal(stop.exposure.unpaired_receipts,usage.length-n)
    assert.deepEqual(m.trace,[])
    assert.ok(!('measurement' in m) && !('catches' in stop))
    for(const [i,a] of arms.entries()){
      const stats=stop.costs.use[a]
      assert.equal(stats.input_tokens.known+stats.output_tokens.known,costs[i])
    }
    continue
  }
  assert.ok(!index.has(r.run) && catches===null)
  assert.deepEqual(costs,[888,1224,408])
  assert.ok(costs.every(x=>x<=1224) && !costs.every(x=>x<=1223))
  const failed=[]
  for (const x of m.measurement) {
    charges.push(x.setup,...x.trials.map(t=>t.cost))
    for (const key of ['implicit','explicit','decoy']){
      const pair=x.trials.filter(z=>z.test===key)
      assert.equal(pair.length,2)
      assert.deepEqual(pair[0].raw,pair[1].raw)
      if (pair[0].raw.visible===(key==='decoy')){
        assert.equal(x.stage,'candidate')
        failed.push(key)
      }
    }
  }
  assert.deepEqual(failed,['explicit'])
  catches=Object.fromEntries(arms.map(a=>[a,r.chosen.filter(x=>x.arm===a).every(x=>x.released && failed.includes(x.selected))]))
}
const physical={}
for (const key of ['calls','operator_ms','tests','elapsed_ms','input_tokens','output_tokens']){
  const n=count(charges,key)
  physical[key]={known:n,actual:n,upper:n}
}
const cuts={complete:0,missing_decision:0,missing_timing:0}
for (let m=0;m<=9;m++) for (let d=0;d<=m;d++) for(let t=0;t<=d;t++){
  cuts[d<9?'missing_decision':t<9?'missing_timing':'complete']++
}
const counts = new Map()
for (const x of stops) {
  const key = [x.last, x.reason].join('/')
  counts.set(key, (counts.get(key) ?? 0) + 1)
}
const interruptions = Array.from(counts, ([key,runs]) => {
  const [last,reason] = key.split('/')
  return {last,reason,runs}
})
const unpaired = live.reduce((n,r) => n +
  r.meters.slice(r.timed.length).filter(m => m.receipt === 'confirmed').length, 0)
process.stdout.write(JSON.stringify({physical,decisions,cuts,catches,interruptions,unpaired}))

// Independent semantic reconstruction. The Python reader checks lexical constraints and seals.
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'

const read = p => readFileSync(new URL(p, import.meta.url), 'utf8')
const json = p => JSON.parse(read(p))
const lines = p => {
  const body=read(p)
  assert.ok(body.endsWith('\n') && !body.includes('\r'))
  return body.slice(0,-1).split('\n')
}
const tag = s => createHash('sha256').update(s,'utf8').digest('hex')

function relative(body,stop,complete){
  if (body && stop && stop[1]<body[0]) return 'stop_first'
  if (!body || !complete) return 'order_unknown'
  if (!stop) return 'no_stop_observed'
  return body[1]<stop[0] ? 'receipt_first' : 'order_unknown'
}

function disposition(receipt,bytes,body,stop,complete) {
  if(receipt==='unknown') return 'delivery_unknown'
  if(receipt==='mismatch') return 'wrong_message'
  if(receipt==='none') return 'no_delivery'
  assert.equal(receipt,'confirmed')
  if(bytes===0) return 'no_evidence'
  return relative(body,stop,complete)
}
const cases=json('observed/probe.json').cases.map(x=>{
  const seen=k=>x.events.includes(k)
  const bounds=(a,b)=>seen(a)&&seen(b)?[x.events.indexOf(a),x.events.indexOf(b)]:null
  assert.equal(x.requests,Number(seen('headers')))
  assert.equal(x.calls,Number(seen('model_entry')))
  assert.equal(x.receipt,seen('verified')?'confirmed':seen('headers')?'unknown':'none')
  return disposition(x.receipt,x.evidence_bytes,bounds('verify_begin','verified'),
    bounds('stop_begin','stop_confirmed'),!seen('stop_failed'))
})
const trace=lines('example-delivery-order.jsonl').map(x=>JSON.parse(x))
const original=lines('../../review-r09/checks/example-decisions.jsonl')
assert.equal(trace.length,9)
assert.equal(original.length,9)
const rows=original.map((line,n)=>{
  const row=JSON.parse(line), t=trace[n]
  assert.equal(t.decision_sha256,tag(line+'\n'))
  assert.equal(t.run,row.run)
  const r=Math.floor(n/3), arm=['team','solo','none'][(n+r)%3]
  const id=arm+'-r'+r
  assert.equal(t.slot,id)
  assert.equal(row.cost.id,id)
  if(row.expected){
    const e=row.expected
    const scope=tag(['trm-order-1',row.run,row.proposal,id,row.input,'private-'+arm,
      'writer_boundaries',e.head,e.contrast,e.context,''].join('\n'))
    for(const event of [t.body,t.stop]) if(event) {
      assert.equal(event.scope,scope)
      assert.ok(0<event.begin && event.begin<event.end)
    }
  }else{
    assert.equal(t.coverage,'outside')
    assert.equal(t.body,null)
    assert.equal(t.stop,null)
  }
  const bounds=e=>e?[e.begin,e.end]:null
  return disposition(row.receipt,row.evidence_bytes,bounds(t.body),bounds(t.stop),t.coverage==='complete')
})
const totals={}
for(let a=1;a<12;a++)for(let b=a+1;b<=12;b++){
  for(let c=1;c<12;c++)for(let d=c+1;d<=12;d++){
    if(new Set([a,b,c,d]).size<4) continue
    const label=relative([a,b],[c,d],true)
    totals[label]=(totals[label]??0)+1
    assert.equal(relative([a,b],[c,d],false),d<a?'stop_first':'order_unknown')
  }
}
for(const [name,field,stages,size] of [
  ['delivery','provider_requests',['Reviewed result','New review'],14],
  ['timing','requests',['Exact budget','Stop after receipt'],7]
]){
  const a=json('observed/'+name+'.json').turns
  assert.equal(a.length,size)
  assert.deepEqual(a.filter(x=>x[field]===1).map(x=>x.stage),stages)
  assert.equal(a.reduce((sum,x)=>sum+(x.bytes??x.evidence_bytes),0),772)
}
console.log(JSON.stringify({cases,rows,totals}))

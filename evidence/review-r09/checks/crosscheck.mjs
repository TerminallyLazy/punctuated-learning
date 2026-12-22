// Independent semantic replay of the public examples. The Python reader checks the
// exact JSONL grammar and duplicate members before this optional cross-check runs.
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'

const read = p => readFileSync(new URL(p, import.meta.url), 'utf8')
const parse = p => JSON.parse(read(p))
const lines = p => read(p).trimEnd().split('\n').map(x => JSON.parse(x))
const hash = x => createHash('sha256').update(x, 'utf8').digest('hex')
const archive = '../../lessons/results/'
const profile = parse('profile.json')
const input = parse(archive + 'rehearsal.json')
const decisions = lines('example-decisions.jsonl')
const attempts = parse('live.json').cases
const menus = profile.menus.writer_boundaries
const arms = ['team','solo','none','solo','none','team','none','team','solo']
const description = 'A familiar change adjusts how a writer assigns a project name to a saved note.'
assert.equal(hash(read('profile.json')), '72edb1085063acc2a82f091c191b0448b6c857dec488f6e8a717fc407c9da1e7')
assert.equal(hash(read(archive + 'rehearsal.json')), 'f79d3e770296bf2933335cf79a0e8e88f2542bd10f95b0691e670c71b05917b1')

function period(item, label) {
  return {
    revision: item.revision, observed_at: item.observed_at, host: item.host_revision,
    reference: 'run/' + label, observed: item.quote
  }
}

function build(n) {
  const rotation = Math.floor(n / 3), arm = arms[n]
  const order = [0,1,2].map(k => menus[(k + rotation) % 3])
  let evidence = profile.absent
  if (arm !== 'none') {
    evidence = JSON.stringify({
      current: { ...period(input.current,'current'), tried: input.procedure.quote },
      historical: period(input.earlier,'contrast'),
      cause_for_E: arm === 'team' ? {why:input.reason.quote} : profile.unknown
    })
  }
  const prompt = [
    '<|im_start|>system', profile.system + '<|im_end|>', '<|im_start|>user',
    profile.evidence, evidence, '', profile.proposal, JSON.stringify(description), '',
    profile.question, ...order.map(([key,words],i) => 'ABC'[i] + '. ' + key + ' | ' + words),
    profile.abstain + '<|im_end|>', '<|im_start|>assistant', ''
  ].join('\n')
  return {arm,rotation,id:arm+'-r'+rotation,order:order.map(([key])=>key),digest:hash(prompt),
    exposure:arm === 'none' ? 0 : Buffer.byteLength(evidence)}
}

function verify(row,slot) {
  assert.equal(row.released, row.status === 'selected')
  if (row.released) {
    assert.equal(row.render_sha256, slot.digest)
    assert.ok(Number.isInteger(row.option_index) && row.option_index >= 0 && row.option_index < 3)
    assert.equal(row.selected, slot.order[row.option_index])
    assert.equal(row.receipt,'confirmed')
  } else {
    for (const key of ['selected','option_index','render_sha256']) assert.equal(row[key],null)
  }
}

assert.equal(decisions.length, 9)
for (const [i, row] of decisions.entries()) {
  const slot = build(i)
  assert.equal(row.v,2)
  assert.equal(row.arm,slot.arm)
  assert.equal(row.rotation,slot.rotation)
  assert.equal(row.cost.id,slot.id)
  assert.deepEqual(row.order,slot.order)
  assert.equal(row.evidence_bytes,row.dispatch ? slot.exposure : 0)
  verify(row,slot)
  if (row.released) {
    assert.throws(()=>verify({...row,selected:slot.order[(row.option_index+1)%3]},slot))
    assert.throws(()=>verify({...row,render_sha256:build((i+1)%9).digest},slot))
  }
}
assert.equal(attempts.length,14)
for (const [i,row] of attempts.entries()) {
  const slot = build(i < 9 ? i : 1)
  assert.equal(row.slot, slot.id)
  assert.equal(row.excerpt_bytes, i===9 ? 0 : i===10 ? build(0).exposure : slot.exposure)
  verify(row,slot)
}
const old = lines(archive+'selection.jsonl')
const measured = parse(archive+'selection_summary.json').items
assert.equal(old.length,54)
for (const [offset,hits,robust] of [[0,14,0],[1,18,3],[2,22,3]]) {
  const groups = new Map()
  for (const row of old) {
    const index = 'ABC'.indexOf(row.response.trim())
    assert.ok(index >= 0 && row.options[index] === row.selected)
    if (measured[row.edit].detectors.includes(row.options[(index+offset)%3])) {
      const key = row.edit+'/'+row.arm
      groups.set(key,(groups.get(key)??0)+1)
    }
  }
  assert.equal([...groups.values()].reduce((x,y)=>x+y,0),hits)
  assert.equal([...groups.values()].filter(count=>count===3).length,robust)
}
console.log(JSON.stringify({rows:decisions.length,attempts:attempts.length,
  released:attempts.filter(x=>x.released).length,archived:old.length}))

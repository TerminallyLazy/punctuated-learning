// Independent, offline Node reader for complete v1 Writer examples.
// Walk the chain backwards. Recompute costs and results from the leaves.
import { createHash } from "node:crypto"
import { lstatSync, readFileSync, readdirSync, existsSync } from "node:fs"
import { join } from "node:path"
import { fileURLToPath } from "node:url"
import { isDeepStrictEqual as same } from "node:util"

const defs = JSON.parse(readFileSync(new URL("records.schema.json", import.meta.url))).$defs
const demand = (ok) => {
  if (!ok) throw Error("invalid")
}
const equal = (left, right) => demand(same(left, right))
const sum = (xs) => xs.reduce((x, y) => x + y, 0)
const utc = (s) => BigInt(Date.parse(s.slice(0, 23) + "Z")) * 1000n + BigInt(s.slice(23, 26))
const ms = (a, b) => {
  const n = utc(b) - utc(a)
  demand(n >= 0n)
  return Number((n + 999n) / 1000n)
}
const keys = Object.keys
const only = (item, mask) => {
  for (const k in mask) equal(item[k], mask[k])
}
const scalar = (s) => {
  for (const c of s) demand(!/^[\uD800-\uDFFF]$/u.test(c))
  return s
}

// JSON.parse discards earlier object members. Decode only a single string
// token at a time and compare decoded keys before inserting any member.
function objectLine(src) {
  let i = 0
  const space = () => {
    while (/[\n\t ]/.test(src[i] ?? "")) i++
  }
  const take = (c) => {
    space()
    if (src[i] !== c) return false
    i++
    return true
  }
  function string() {
    space()
    const left = i
    demand(src[i++] === '"')
    while (i < src.length) {
      const c = src[i++]
      if (c === '"') return scalar(JSON.parse(src.slice(left, i)))
      if (c === "\\") i++
    }
    throw Error("missing quote")
  }
  function value() {
    if (take("{")) {
      const data = {}
      if (!take("}")) {
        do {
          const k = string()
          demand(!Object.hasOwn(data, k) && take(":"))
          Object.defineProperty(data, k, { value: value(), enumerable: true })
        } while (take(","))
        demand(take("}"))
      }
      return data
    }
    if (take("[")) {
      const list = []
      if (!take("]")) {
        do {
          list.push(value())
        } while (take(","))
        demand(take("]"))
      }
      return list
    }
    if (src[i] === '"') return string()
    const match = /^(?:false|true|null|0|[1-9][0-9]{0,12})/.exec(src.slice(i))
    demand(match)
    i += match[0].length
    if (match[0] === "false") return false
    if (match[0] === "true") return true
    if (match[0] === "null") return null
    return Number(match[0])
  }
  const result = value()
  space()
  equal(i, src.length)
  return result
}

function fits(spec, v) {
  if (spec.$ref) {
    const id = spec.$ref.slice(8)
    if (!fits(defs[id], v)) return false
    if (id === "utc") {
      const date = new Date(v.slice(0, 23) + "Z")
      return isFinite(+date) && date.toISOString().slice(0, 23) === v.slice(0, 23)
    }
    return true
  }
  if (Object.hasOwn(spec, "const")) return v === spec.const
  if (spec.enum) return spec.enum.includes(v)
  if (spec.anyOf) return spec.anyOf.some((o) => fits(o, v))
  if (spec.oneOf) return spec.oneOf.filter((o) => fits(o, v)).length === 1
  switch (spec.type) {
    case "null":
      return v === null
    case "integer":
      return Number.isSafeInteger(v) && v >= spec.minimum && v <= spec.maximum
    case "boolean":
      return typeof v === "boolean"
    case "string": {
      if (typeof v !== "string") return false
      const n = [...v].length
      return (
        n >= (spec.minLength ?? 0) &&
        n <= (spec.maxLength ?? Infinity) &&
        (!spec.pattern || new RegExp(spec.pattern, "u").exec(v)?.[0] === v)
      )
    }
    case "array":
      return (
        Array.isArray(v) &&
        v.length >= spec.minItems &&
        v.length <= spec.maxItems &&
        v.every((a) => fits(spec.items, a))
      )
    case "object":
      return (
        v !== null &&
        typeof v === "object" &&
        !Array.isArray(v) &&
        keys(v).length === spec.required.length &&
        spec.required.every((k) => Object.hasOwn(v, k) && fits(spec.properties[k], v[k]))
      )
    default:
      throw Error("unsupported schema")
  }
}

function openRound(root) {
  const folders = { held: join(root, "held"), run: join(root, "run") }
  const todo = new Set()
  for (const folder of Object.values(folders)) {
    demand(lstatSync(folder).isDirectory())
    readdirSync(folder).forEach((f) => todo.add(join(folder, f)))
  }
  const read = (folder, name, kind) => {
    const path = join(folders[folder], name)
    demand(todo.delete(path))
    const meta = lstatSync(path)
    demand(meta.isFile() && meta.nlink === 1 && meta.size <= 8388608)
    const bytes = readFileSync(path)
    demand(bytes.at(-1) === 10 && bytes.at(-2) !== 10 && !bytes.includes(13))
    const raw = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes.subarray(0, -1))
    const parse = (line) => {
      const data = objectLine(line)
      demand(fits(defs[kind], data))
      return data
    }
    const doc = name.endsWith(".jsonl") ? raw.split("\n").map(parse) : parse(raw)
    return [doc, createHash("sha256").update(bytes).digest("hex")]
  }
  const docs = {},
    hashes = {},
    times = {},
    pins = {},
    seals = {}
  const schedule = {
    "07-score": ["score.json"],
    "06-measured": ["measurements.json"],
    "05-decisions": ["decisions.jsonl"],
    "04-case": ["input.json", "case.json"],
    "03-lessons": ["controls.json", "sources.json", "lessons.json"],
    "02-teach": ["predictions.jsonl"],
    "01-plan": ["plan.json"],
  }
  let expected,
    run,
    deadline = "Z"
  for (const [id, names] of Object.entries(schedule)) {
    const step = id.substring(3)
    const [hold] = read("held", id + ".json", "anchor")
    const [seal, digest] = read("held", id + ".seal.json", "seal")
    if (expected !== undefined) equal(expected, digest)
    expected = seal.previous
    run ??= hold.run
    only(hold, { step, run, digest, closed: seal.closed })
    only(seal, { step, run })
    equal(
      seal.members.map((x) => x.file),
      names,
    )
    demand(seal.closed < deadline)
    pins[step] = digest
    seals[step] = deadline = seal.closed
    for (const ref of seal.members.reverse()) {
      const key = ref.file.split(".")[0]
      const type = { predictions: "prediction", decisions: "decision" }[key] ?? key
      const [doc, h] = read(key === "sources" ? "held" : "run", ref.file, type)
      equal(ref.digest, h)
      demand(ref.closed < deadline)
      for (const row of [doc].flat()) equal(row.run, run)
      docs[key] = doc
      hashes[key] = h
      times[key] = deadline = ref.closed
    }
  }
  equal(expected, null)
  return { docs, hashes, times, seals, pins, todo, read, held: folders.held }
}

const axes = ["input_tokens", "output_tokens", "calls", "tests", "elapsed_ms", "operator_ms"]
const group = ["team", "solo", "none"]
const blindOrder = ["team", "solo", "none", "solo", "none", "team", "none", "team", "solo"]
class Limit extends Error {}
function investigate(pkg) {
  const { docs, hashes: h, times, seals, pins, read, held, todo } = pkg
  const {
    plan: p,
    controls: tc,
    lessons: l,
    sources,
    case: secret,
    input,
    decisions: log,
    measurements: m,
    score,
  } = docs
  const pair = group.slice(0, 2)
  const ids = new Set()
  let previous = "",
    unclear = false,
    excess = false
  function measure(work, parent, file, requiredId) {
    if (requiredId !== undefined) equal(requiredId, work.id)
    demand(!ids.has(work.id))
    ids.add(work.id)
    demand(
      previous < work.start &&
        seals[parent] < work.start &&
        work.start <= work.finish &&
        work.finish < times[file],
    )
    previous = work.finish
    let grant
    if (work.permit !== null) {
      const name = work.id + ".permit.json"
      if (!existsSync(join(held, name))) throw new Limit("unbounded")
      const [permit, digest] = read("held", name, "permit")
      equal(digest, work.permit)
      only(permit, {
        attempt: work.id,
        parent: pins[parent],
        controller: p.controller,
        control: p.enforcement,
        run: p.run,
      })
      demand(permit.issued > seals[parent] && permit.issued < work.start)
      grant = permit.ceilings
      for (const k of axes) {
        equal(grant[k] === null, permit.guards[k] === null)
        if (work[k] !== null && grant[k] !== null) demand(grant[k] >= work[k])
      }
    }
    const top = {}
    for (const k of axes) {
      top[k] = work[k] ?? grant?.[k]
      if (top[k] == null) throw new Limit("unbounded")
      if (work[k] === null) unclear = true
    }
    if (work.elapsed_ms !== null) {
      equal(ms(work.start, work.finish), work.elapsed_ms)
      if (work.operator_ms !== null) demand(work.operator_ms <= work.elapsed_ms)
    }
    if (["predictions", "decisions"].includes(file)) {
      demand(top.calls <= 1 && top.tests === 0)
      if (top.calls) demand(top.input_tokens > 0)
      else demand(!top.input_tokens && !top.output_tokens)
      if (file === "decisions") demand(top.input_tokens < 2048 && top.output_tokens <= 1)
    }
    return { work, top }
  }
  function complete(x, parent, file) {
    equal(x.state, "complete")
    return measure(x, parent, file)
  }
  function totals(records) {
    const result = {}
    for (const k of axes) {
      let known = 0,
        upper = 0,
        all = true
      for (const { work, top } of records) {
        if (work[k] === null) all = false
        else known += work[k]
        upper += top[k]
      }
      result[k] = { known, upper, actual: all ? known : null }
    }
    return result
  }
  function cap(limit, privateCost, n, common = {}) {
    for (const k in limit) {
      const amount = (x) =>
        k === "tokens"
          ? (x.input_tokens?.upper ?? 0) + (x.output_tokens?.upper ?? 0)
          : (x[k]?.upper ?? 0)
      if (n * amount(privateCost) + amount(common) > n * limit[k]) excess = true
    }
  }

  const menu = p.menu
  equal([...menu].sort(), ["decoy", "explicit", "implicit"])
  only(p, {
    family: "writer",
    key: "writer_boundaries",
    check: "trm.writer_boundaries",
    restoration: p.base,
    parent: p.base.commit,
    interleaving: blindOrder,
  })
  only(p.hosts, { old: null, new: null })
  for (const field of ["commit", "tree"]) {
    equal(new Set([p.edit[field], secret.candidate[field], p.base[field]]).size, 3)
  }
  for (const rule of Object.values(p.retention)) {
    demand(rule.delete_at > seals.score && new Set(rule.readers).size === rule.readers.length)
  }
  const common = { key: p.key, probe: p.probe, check: p.check }
  const prep = { team: [], solo: [], shared: [] }
  const use = { team: [], solo: [], none: [], shared: [] }
  const stages = ["base", "edit", "restored"]
  const positions = stages.flatMap((stage) => menu.map((test) => [stage, test]))
  equal(docs.predictions.length, 4)
  for (const k of keys(p.prediction_pool)) demand(p.prediction_pool[k] <= p.prepare[k])
  for (const [i, row] of docs.predictions.entries()) {
    const arm = i < 2 ? "team" : "solo",
      pass_no = (i % 2) + 1
    only(row, { arm, pass_no, plan: h.plan, at: row.cost.finish })
    only(row.cost, { state: "complete", calls: 1 })
    demand(menu.includes(row.test))
    equal(
      row.forecasts.map((f) => [f.stage, f.test]),
      positions,
    )
    const rec = measure(row.cost, "plan", "predictions", arm + "-p" + pass_no)
    const half = totals([rec, rec])
    cap(p.prediction_pool, half, 1)
    prep[arm].push(rec)
  }
  function repeats(body, stageList, source, dest, shared) {
    only(body, { ...common, complete: true, reason: null })
    body.setup.forEach((x) => shared.push(complete(x, source, dest)))
    const classified = {},
      last = {},
      binaries = {}
    let index = 0
    for (const s of stageList) {
      classified[s] = {}
      const subj = s === "candidate" ? secret.candidate : s === "edit" ? p.edit : p.base
      for (const test of menu) {
        const matched = new Set()
        for (const repeat of [1, 2]) {
          const x = body.trials[index++]
          binaries[s] ??= x.binary
          only(x, {
            test,
            repeat,
            stage: s,
            expected: subj,
            observed: subj,
            hosts: p.hosts,
            probe: p.probe,
            binary: binaries[s],
          })
          demand(x.raw.family === "writer" && x.cost.tests === 1)
          const visible = x.raw.visible
          const passed = test === "decoy" ? !visible : visible
          const verdict = visible === null ? "unresolved" : passed ? "pass" : "fail"
          equal(x.verdict, verdict)
          matched.add(verdict)
          shared.push(complete(x.cost, source, dest))
          last[s] = x.cost.finish
        }
        classified[s][test] = matched.size === 1 ? [...matched][0] : "unresolved"
      }
    }
    equal(index, body.trials.length)
    return { classified, last }
  }
  only(tc, { plan: h.plan, predictions: h.predictions, menu })
  const { classified: training, last } = repeats(
    tc,
    [...stages, "approval"],
    "teach",
    "controls",
    prep.shared,
  )
  for (const stage of ["base", "restored", "approval"])
    demand(menu.every((k) => training[stage][k] === "pass"))
  demand(
    !Object.values(training.edit).includes("unresolved") &&
      Object.values(training.edit).includes("fail"),
  )
  only(l, {
    ...common,
    plan: h.plan,
    predictions: h.predictions,
    controls: h.controls,
    sources: h.sources,
    menu,
  })
  demand(l.team.facts === l.solo.facts && l.team.store !== l.solo.store)
  previous = times.controls
  for (const a of pair) {
    const record = l[a]
    const addr = sources[a]
    only(addr, { ...common, store: record.store })
    demand(record.current.trial !== record.contrast.trial)
    for (const role of ["current", "contrast"]) {
      const src = addr[role],
        copy = record[role]
      const live = role === "current"
      const stage = live ? "approval" : "edit"
      only(src, {
        role: live ? role : "historical_contrast_only",
        subject: live ? p.base : p.edit,
        stage,
        host: null,
        observed: last[stage],
        controls: { file: "controls.json", digest: h.controls },
      })
      demand(src.review_days < src.retain_days)
      equal(utc(src.due) - utc(src.observed), BigInt(src.review_days) * 86400000000n)
      equal(utc(src.expires) - utc(src.observed), BigInt(src.retain_days) * 86400000000n)
      if (!live)
        equal(tc.contrast, {
          draft: src.draft.digest,
          report: src.report.digest,
          proof: src.proof.digest,
        })
      for (const k of ["proof", "report", "draft", "filing"]) equal(copy[k], src[k].digest)
      for (const k of ["subject", "due", "expires", "trial", "reference", "host"]) equal(copy[k], src[k])
      for (const k of ["observed", "reference", "inputs", "due", "expires"])
        equal(src[k], sources.team[role][k])
      only(copy, { verdict: live ? "pass" : "fail", derived_from: menu })
    }
    if (record.basis === "unknown") equal(record.cause_pass, null)
    else
      equal(
        docs.predictions
          .filter((x) => x.arm === a && x.forecasts.every((f) => training[f.stage][f.test] === f.result))
          .map((x) => x.pass_no),
        [record.cause_pass],
      )
    prep[a].push(complete(record.filing_cost, "teach", "sources"))
  }
  l.shared.forEach((c) => prep.shared.push(complete(c, "teach", "sources")))
  for (const a of pair) cap(p.prepare, totals(prep[a]), 2, totals(prep.shared))
  const proposal = secret.proposal
  only(input, { plan: h.plan, lessons: h.lessons, proposal, key: p.key, menu, order: blindOrder })
  only(secret, { input: h.input, base: p.base })
  equal(new Set([proposal, ...secret.excluded.map((x) => x.proposal)]).size, secret.excluded.length + 1)
  demand(secret.frozen > times.input && secret.frozen < times.case)
  for (const c of secret.setup) use.shared.push(complete(c, "lessons", "input"))
  equal(log.length, 9)
  const slots = []
  for (let i = 0; i < 9; i++) {
    const x = log[i],
      c = x.cost,
      rotation = Math.floor(i / 3),
      arm = blindOrder[i]
    const selected = x.status === "selected",
      stopped = x.status === "withheld",
      lost = x.status === "suppressed"
    const order = menu.map((_, j) => menu[(j + rotation) % 3])
    only(x, { arm, rotation, order, input: h.input, proposal, dispatch: !stopped, released: selected })
    equal(c.state, stopped || lost ? x.status : "complete")
    if (selected) demand(menu.includes(x.selected) && x.reason === null)
    else demand(x.selected === null && x.reason !== null)
    if (arm === "none") only(x, { expected: null, observed: null })
    else {
      const entry = l[arm]
      equal(x.expected, {
        head: entry.current.trial,
        contrast: entry.contrast.trial,
        context: entry.packet,
      })
      if (!lost && !stopped) {
        equal(x.observed, x.expected)
        demand(c.finish < entry.current.due && c.finish < entry.contrast.due)
      }
    }
    switch (x.receipt) {
      case "none":
        equal(x.evidence_bytes, 0)
        only(c, { calls: 0, input_tokens: 0, output_tokens: 0 })
        break
      case "confirmed":
        demand(x.dispatch && (arm === "none" ? x.evidence_bytes === 0 : x.evidence_bytes > 0))
        break
      case "unknown":
        demand(lost && x.evidence_bytes === null)
        break
    }
    if (stopped) equal(x.receipt, "none")
    if (!lost && !stopped) {
      demand(x.receipt === "confirmed" && c.calls === 1 && c.input_tokens !== null)
      if (x.status !== "invalid") equal(c.output_tokens, 1)
    }
    use[arm].push(measure(c, "case", "decisions", arm + "-r" + rotation))
    slots.push({ id: c.id, status: x.status })
  }
  only(m, {
    case: h.case,
    decisions: h.decisions,
    start: m.setup[0].start,
    finish: m.trials.at(-1).cost.finish,
  })
  const { classified } = repeats(m, ["base", "candidate"], "decisions", "measurements", use.shared)
  for (const a of group) cap(p.use, totals(use[a]), 3, totals(use.shared))
  if (excess) throw new Limit("over")
  equal(todo.size, 0)
  const failures = menu.filter((t) => classified.candidate[t] === "fail")
  let status = failures.length ? "detectable" : "stable"
  if (menu.some((t) => classified.candidate[t] === "unresolved")) status = "unresolved"
  if (menu.some((t) => classified.base[t] !== "pass")) status = "invalid_base"
  const catches = {},
    comparisons = {}
  for (const a of group) {
    catches[a] =
      status === "detectable"
        ? log.filter((x) => x.arm === a && failures.includes(x.selected)).length === 3
        : null
  }
  for (const k of ["team_solo", "team_none", "solo_none"]) {
    const [a, b] = k.split("_")
    comparisons[k] =
      status !== "detectable" ? null : catches[a] === catches[b] ? "tie" : catches[b] ? "loss" : "gain"
  }
  const budget = unclear ? "bounded" : "exact"
  const fold = (table) => Object.fromEntries(keys(table).map((a) => [a, totals(table[a])]))
  const costs = { preparation: fold(prep), use: fold(use) }
  const confirmed = m.trials.find(
    (t) => t.stage === "candidate" && t.repeat === 2 && failures.includes(t.test),
  )
  const timing = {
    measurement_ms: ms(m.start, m.finish),
    first_failure_ms: confirmed ? ms(secret.frozen, confirmed.cost.finish) : null,
  }
  only(score, {
    proposal,
    case: h.case,
    decisions: h.decisions,
    measurements: h.measurements,
    prior: pins.measured,
    excluded: secret.excluded,
    status,
    budget,
    reason: status === "detectable" ? null : status,
    slots,
    failures,
    catches,
    comparisons,
    costs,
    timing,
  })
  return { result: "accept", budget, status, catches, failures, costs }
}
try {
  const source = process.argv[2] ?? fileURLToPath(new URL("example", import.meta.url))
  console.log(JSON.stringify(investigate(openRound(source))))
} catch (err) {
  if (process.env.R07_DEBUG === "1") console.error(err.message, err.stack)
  console.log(
    JSON.stringify(
      err instanceof Limit
        ? { result: "exclude", budget: err.message, catches: null }
        : { result: "reject", catches: null },
    ),
  )
}

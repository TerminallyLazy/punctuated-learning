# Did the choice change when the proposal changed?

[Consolidated review](../consolidated_review_report.md) · Independent reanalysis of [six archived edits](../lessons/data/selection_plan.md) · 21 December 2026

**Each pair of edits needed different tests. In all nine comparisons the reader made the same sequence of choices for both edits.** This was visible after re-scoring the saved choices against the measurements. It explains why an aggregate count like 5/18 can hide a problem. A reader could choose a familiar test for the whole category even when two changes in that category call for different tests.

The discovery is exploratory. The original study targeted six known edits on one setup. It used prior and revised records, with no team-versus-solo experiment. Two different proposals can reasonably lead to the same first test when their descriptions are ambiguous. The observations cannot establish that a model ignored a prompt or why it made a choice.

## What changed within each pair

Each cell shows the three test IDs chosen as the menu rotated, **the same for each of the two edits in that row**. IDs are decoded from the rotated menu, so a repeated test need not have occupied the same letter each time.

| Pair of proposals | Check that caught each edit, in order | No record | Prior record | Revised record |
|---|---|---|---|---|
| Finder cleanup / scanner | `startup` / `status` | link, link, link | link, link, link | link, link, link |
| Plugin chat / worker | `old` / `new` | old, new, reply | reply, old, new | old, old, new |
| Writer omitted / override | `implicit` / `decoy` | implicit, decoy, implicit | implicit, explicit, implicit | implicit, explicit, implicit |

The Finder link check detected neither archived edit. The [fixture classification issue](reproduction.md) concerns how a **future** link failure would score. The saved measurements do not establish such a failure.

| What was measured | No record | Prior record | Revised record |
|---|---:|---:|---:|
| Edits caught in all three menu positions | 0/6 | 0/6 | 0/6 |
| Individual catches across the 18 choices | 5 | 4 | 5 |
| Average input tokens per choice | 156.7 | 306.0 | 345.0 |

The revised record gained two successful choices and lost two against no record. Equal accuracy here came with more prompt tokens. The nine comparisons are three families crossed with three conditions, **not nine independent trials**. The three rotations of one proposal test sensitivity to menu order. They do not triple the number of proposals.

## Decision for the next test

Keep the proposal as the unit of analysis and score all conditions even when the team and solo lessons are equivalent. Before looking at new outcomes, specify a secondary check for different proposals that share a test menu. Where their stable failing tests are disjoint, report whether the choices change appropriately under matched menu orders. If there are no eligible pairs, report that. Do not select proposals retrospectively to manufacture the contrast. A changed choice alone earns no credit. Only an independently measured catch counts.

## Reproduce from the frozen choices

Run from the packet or workspace root with Python assertions enabled. This invokes the [archived scorer](../lessons/experiments/score_selection.py) without building the edits or contacting a model. It checks the original [choice log](../lessons/results/selection.jsonl), [measurement data](../lessons/results/selection_edits.json) and [published summary](../lessons/results/selection_summary.json). The within-family comparison was added for this review.

~~~bash
(
set -e
cd lessons/experiments
python3 -B - <<'PY'
import json
from score_selection import score
from build_history import ROOT
base = ROOT / 'results'
data = score(base/'selection.jsonl',base/'selection_edits.json')
assert data == json.loads((base/'selection_summary.json').read_text())
same = n = 0
for family in sorted(data['options']):
    pair = sorted(k for k,v in data['items'].items() if v['case']==family)
    assert len(pair)==2
    a,b = [data['items'][k] for k in pair]
    assert set(a['detectors']).isdisjoint(b['detectors'])
    print(family, *pair, a['detectors'], b['detectors'])
    for arm in ('none','prior','revised'):
        left,right = (r['by_arm'][arm]['choices'] for r in (a,b))
        assert len(left)==len(right)==3
        n+=1
        same+=left==right
        print(' ',arm,' '.join(left),'|',' '.join(right))
print('Identical three-order choices for different same-family edits:',same,'of',n)
assert same==n==9
PY
)
~~~

Observed output

~~~text
finder cleanup scanner ['startup'] ['status']
  none link link link | link link link
  prior link link link | link link link
  revised link link link | link link link
host chat worker ['old'] ['new']
  none old new reply | old new reply
  prior reply old new | reply old new
  revised old old new | old old new
inferred_project omitted override ['implicit'] ['decoy']
  none implicit decoy implicit | implicit decoy implicit
  prior implicit explicit implicit | implicit explicit implicit
  revised implicit explicit implicit | implicit explicit implicit
Identical three-order choices for different same-family edits: 9 of 9
~~~

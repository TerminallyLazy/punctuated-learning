"""Retain format adherence, the post-hoc leading choice and the separately balanced run."""
import json
import re
from collections import Counter,defaultdict
from pathlib import Path
import balanced
import reading

ROOT=Path(__file__).resolve().parents[1]
def rows(file):return list(map(json.loads,(ROOT/'results'/file).read_text().splitlines()))

def summarize():
    first=rows('reading.jsonl')
    assert len(first)==112
    baseplan={(c,k,a):target for c,k,a,q,target in reading.jobs()}
    initial={}
    for x in first:
        assert x['expected']==baseplan.pop((x['case'],x['kind'],x['arm']))
        assert x['correct']==(x['response'].strip()==x['expected'])
        match=re.fullmatch(r'([ABC])(?:\..*)?',x['response'].strip())
        assert match,x
        x['leading']=match[1]==x['expected']
    for key in reading.ARMS:
        group=[r for r in first if r['arm']==key]
        initial[key]=dict(exact=sum(r['correct'] for r in group),leading=sum(r['leading'] for r in group),
            leading_kinds=[sum(r['leading'] for r in group if r['kind']==k) for k in reading.KINDS],
            tokens=round(sum(r['prompt'] for r in group)/len(group),1))
    sample=rows('balanced.jsonl')
    trialplan={(c,k,i,a):target for c,k,i,a,q,target in balanced.jobs()}
    assert len(sample)==192
    by_question=defaultdict(lambda:defaultdict(list))
    by_turn=defaultdict(dict)
    for r in sample:
        c,k,i,a=r['case'],r['kind'],r['rotation'],r['arm']
        assert r['generated']<=1
        assert trialplan.pop((c,k,i,a))==r['expected']
        assert r['correct']==(r['response'].strip()==r['expected'])
        by_question[(c,k)][a].append(r['correct'])
        by_turn[(c,k,i)][a]=r['correct']
    assert len(by_turn)==96 and not trialplan
    result={}
    for arm in balanced.ARMS:
        group=[r for r in sample if r['arm']==arm]
        assert Counter(r['expected'] for r in group)==dict(A=32,B=32,C=32)
        result[arm]=dict(correct=sum(r['correct'] for r in group),robust=sum(all(x[arm]) for x in by_question.values()),
           exact_letter=sum(r['response'].strip() in ('A','B','C') for r in group),
           by_case={c:sum(r['correct'] for r in group if r['case']==c) for c in balanced.BANK},
           kinds=[sum(r['correct'] for r in group if r['kind']==k) for k in reading.KINDS],
           tokens=round(sum(r['prompt'] for r in group)/len(group),1))
    result['gains']=sum(v['compact_pair'] and not v['no_record'] for v in by_turn.values())
    result['losses']=sum(v['no_record'] and not v['compact_pair'] for v in by_turn.values())
    result['loss_items']=[list(k) for k,v in by_turn.items() if v['no_record'] and not v['compact_pair']]
    diffs=[sum(v['compact_pair'])-sum(v['no_record']) for v in by_question.values()]
    result['questions']={'better':sum(d>0 for d in diffs),'same':diffs.count(0),'worse':sum(d<0 for d in diffs)}
    return dict(initial=initial,balanced=result)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    report=summarize()
    print(json.dumps(report['balanced'],indent=2))
    (ROOT/'results/reader_summary.json').write_text(json.dumps(report,indent=2)+'\n')

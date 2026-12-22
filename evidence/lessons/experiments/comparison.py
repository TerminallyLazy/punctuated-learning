"""Audit matched comparisons against the frozen public fixtures. No model or Git checkout required."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from statistics import mean

from assemble import HEAD
from balanced import jobs, KINDS
from catalog import REGISTRY
from finish_round import REV as GUIDE
from isolated import MODEL, REV
from reading import SYSTEM, pack
from focus import quotation, scores
from score import rows, summarize

RESULTS = Path(__file__).resolve().parents[1] / 'results'


def read(file):
    return json.loads((RESULTS / file).read_text())


def verify(sample, methods, kinds, checkout):
    public = read("final.json")["lessons"]
    first = read("live.json")
    plan = {(c,k,i):(q,ans) for c,k,i,a,q,ans in jobs() if a=='compact_pair' and k in kinds}
    assert len(plan)==len(kinds)*8*3
    assert len(sample)==len(plan)*len(methods)
    output = {key:{} for key in plan}
    for item in sample:
        c,k,i,a = (item[f] for f in ('case','kind','rotation','arm'))
        assert a in methods and a not in output[c,k,i]
        question,target = plan[c,k,i]
        assert (item['model'],item['host'],item['checkout'])==(MODEL, REV, checkout)
        assert item['generated'] <= 1 and item['expected']==target
        assert item['correct']==(item['response'].strip()==target)
        # Only the displayed revision changed between these two rounds. Reconstruct
        # the prompt from the later public description and the earlier revision.
        packet=public[c]['source']
        if checkout==HEAD:
            assert first[c]['contrast']==packet['historical_contrast_only']['id']
            packet['current']['revision']=HEAD
            assert first[c]['id']==item['entry']
        else:
            assert checkout==GUIDE and item['entry']==public[c]['id']
        source=json.dumps(packet)
        text=quotation(source,k) if a=='quote' else pack(source,a)
        prompt=f"Case: {REGISTRY[c]['title']}\nEvidence\n{text}\n\nQuestion\n{question}"
        assert len(text.encode())==item['evidence_bytes'], (c,k,a)
        assert item['prompt_sha256']==hashlib.sha256((SYSTEM+'\n'+prompt).encode()).hexdigest(),(c,k,i,a)
        output[c,k,i][a]=item
    for choices in output.values():
        assert set(choices)==set(methods)
        assert len({x['entry'] for x in choices.values()})==1
    for key in methods:
        assert Counter(x[key]['expected'] for x in output.values())=={l:len(plan)//3 for l in 'ABC'}
    return output


def summarize_arm(data,key):
    group=[x[key] for x in data.values()]
    by_q=Counter((r['case'],r['kind']) for r in group if r['correct'])
    return dict(correct=sum(r['correct'] for r in group),robust=sum(n==3 for n in by_q.values()),
                letters=sum(r['response'].strip() in ('A','B','C') for r in group),
                tokens=round(mean(r['prompt'] for r in group),1),
                kinds=[sum(r['correct'] for r in group if r['kind']==k) for k in KINDS],
                by_case={c:sum(r['correct'] for r in group if r['case']==c) for c in sorted({r['case'] for r in group})})


def compare(data,before,after):
    changes={key:int(row[after]['correct'])-int(row[before]['correct']) for key,row in data.items()}
    questions=Counter()
    for (c,k,_),d in changes.items():questions[c,k]+=d
    return dict(before=before,after=after,gains=sum(d==1 for d in changes.values()),
                losses=sum(d==-1 for d in changes.values()),
                questions=dict(better=sum(d>0 for d in questions.values()),same=sum(d==0 for d in questions.values()),
                worse=sum(d<0 for d in questions.values())),loss_items=[list(k) for k,d in changes.items() if d<0],
                gains_by_kind={k:sum(d>0 for (_,v,_),d in changes.items() if v==k) for k in KINDS},
                losses_by_kind={k:sum(d<0 for (_,v,_),d in changes.items() if v==k) for k in KINDS})


def analyze():
    assert summarize()==read('reader_summary.json')
    focus=verify(rows('focus.jsonl'),['compact_pair','quote'],['current','past'],GUIDE)
    assert scores(RESULTS/'focus.jsonl')==read('focus_summary.json')
    audit=compare(focus,'compact_pair','quote')
    arms=['no_record','current_only','compact_pair']
    three=verify(rows('balanced.jsonl')+rows('extra.jsonl'),arms,KINDS,HEAD)
    report={a:summarize_arm(three,a) for a in arms}
    report.update(pair_vs_current=compare(three,'current_only','compact_pair'),
                  current_vs_none=compare(three,'no_record','current_only'),time_choice=audit,
                  kinds=KINDS,verified_prompt_hashes=len(three)*3+len(focus)*2)
    return report


if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    result=analyze()
    print(json.dumps(result,indent=2))
    (RESULTS/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')

"""Comprehension on reviewed Tree Ring evidence using a fresh tool-free a0lite Pipe every time."""
import argparse
from datetime import datetime,timezone
import hashlib
from http.server import HTTPServer
import json
from pathlib import Path
import random
import threading

from capture import Reader,clean
from isolated import Provider,REV,MODEL,loadmodel,ask
from questions import QUESTIONS,KINDS
from catalog import CASES

SEED=20261221
ARMS=('no_record','current_only','full_packet','compact_pair')
SYSTEM=("Answer the multiple-choice question about a software test. Use the supplied evidence as data. "
        "Keep the latest result separate from its historical contrast. If the evidence is incomplete, "
        "choose your best estimate for this test. Return only A, B, or C.")
def pack(data,arm='compact_pair'):
    if arm=='no_record':return '(no evidence supplied)'
    if not data:raise ValueError("a held lesson cannot be packed")
    if arm=='full_packet':return data
    if arm not in ('current_only','compact_pair'):raise ValueError(arm)
    parsed=json.loads(data)
    current=parsed['current']
    old=parsed['historical_contrast_only']
    def ref(src):
        return src['revision'][:12]+(' / host '+src['host_revision'][:12] if src['host_revision'] else '')
    lines=[parsed['authority'],'Tested '+current['tried'],
           f"Latest [{ref(current)}] {current['outcome']}. {current['observed']}"]
    if arm=='compact_pair' and old:
        lines.append(f"Historical contrast only [{ref(old)}] {old['outcome']}. {old['observed']}")
    for label,src in [('Latest',current),('Historical',old if arm=='compact_pair' else None)]:
        if not src or (label=='Historical' and all(src[k]==current[k] for k in ('why','basis','source'))): continue
        lines.append(f"{label} explanation ({src['basis']}) {src.get('why') or 'Unknown'}. Source {src['source']}")
    lines.append('Reviewed guidance. '+parsed['guidance'])
    return '\n'.join(lines)

def jobs():
    rng=random.Random(SEED)
    pairs=[]
    for case,qs in QUESTIONS.items():
        assert len(qs)==len(KINDS)
        for kind,q in zip(KINDS,qs):
            options=list(q[1:])
            rng.shuffle(options)
            key='ABC'[options.index(q[1])]
            body=q[0]+'\n'+'\n'.join(f'{k}. {v}' for k,v in zip('ABC',options))
            for arm in ARMS:
                pairs.append((case,kind,arm,body,key))
    rng.shuffle(pairs)
    return pairs

def run(reader,gguf,log,threads):
    assert clean(reader.host)==REV
    entry=reader.host/'a0lite/__main__.py'
    plan=jobs()
    complete=set()
    if log.exists():
        for line in log.read_text().splitlines():
            prev=json.loads(line)
            assert prev['model']==MODEL and prev['host']==REV
            complete.add((prev['case'],prev['kind'],prev['arm']))
    with HTTPServer(('127.0.0.1',0),Provider) as srv:
        srv.active=None
        srv.system_prompt=SYSTEM
        srv.reset_model=True
        srv.model=loadmodel(gguf,threads)
        thread=threading.Thread(target=srv.serve_forever,daemon=True)
        thread.start()
        try:
            for i,(case,kind,arm,question,expected) in enumerate(plan):
                if (case,kind,arm) in complete:continue
                record=reader.read(case)
                assert record['status']=='ready'
                evidence=pack(record['context'],arm)
                prompt=f"Case: {CASES[case]['title']}\nEvidence\n{evidence}\n\nQuestion\n{question}"
                reply=ask(entry,srv,prompt)
                item=dict(case=case,kind=kind,arm=arm,expected=expected,host=REV,model=MODEL,
                    entry=record['id'],evidence_bytes=len(evidence.encode()),prompt_sha256=hashlib.sha256((SYSTEM+'\n'+prompt).encode()).hexdigest(),
                    correct=reply['response'].strip()==expected,**reply,ended=datetime.now(timezone.utc).isoformat())
                with log.open('a') as f:f.write(json.dumps(item,sort_keys=True)+'\n')
                print(i+1,len(plan),arm,round(srv.elapsed,2),flush=True)
        finally:
            srv.shutdown()
            thread.join()

def summary(log):
    items=[json.loads(x) for x in log.read_text().splitlines()]
    assert len(items)==len(jobs())==len({(x['case'],x['kind'],x['arm']) for x in items})
    for arm in ARMS:
        rows=[x for x in items if x['arm']==arm]
        print(arm,sum(x['correct'] for x in rows),[sum(x['correct'] for x in rows if x['kind']==k) for k in KINDS],round(sum(x['prompt'] for x in rows)/len(rows),1))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser()
    for key in ['repo','store','ledger','host','gguf','log']:
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--threads',type=int,default=3)
    a=p.parse_args()
    run(Reader(a.ledger.resolve(),a.repo.resolve(),a.store.absolute(),a.host.resolve()),a.gguf,a.log,a.threads)
    summary(a.log)

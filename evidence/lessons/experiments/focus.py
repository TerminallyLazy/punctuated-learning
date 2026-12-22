"""After-error test of a caller-selected time. The original brief must pass every check first."""
from datetime import datetime,timezone
from http.server import HTTPServer
from pathlib import Path
import argparse
import hashlib
import json
import random
import threading
from balanced import jobs
from reading import SYSTEM, pack
from capture import Reader,clean
from catalog import REGISTRY
from finish_round import REV as CHECKOUT
from isolated import Provider,REV,MODEL,loadmodel,ask

def quotation(content,which):
    source=json.loads(content)
    if source['applicability']!='ready' or which not in ('current','past'): raise ValueError('only exact tested observations can be quoted')
    row=source['current'] if which=='current' else source['historical_contrast_only']
    if not row:raise ValueError("no checked contrast")
    title='Latest tested result' if which=='current' else 'Earlier observation only. Historical evidence, no current authority'
    host=' / host '+row['host_revision'][:12] if row['host_revision'] else ''
    return f"{title} [{row['revision'][:12]}{host}]\n{row['tried']}\n{row['observed']}\nSource {row['source']}"

def run(reader,model,log):
    assert clean(reader.host)==REV and clean(reader.repo)==CHECKOUT
    todo=[(c,k,i,arm,q,expected) for c,k,i,_,q,expected in jobs() if _=='compact_pair' and k in ('past','current') for arm in ['compact_pair','quote']]
    random.Random(281).shuffle(todo)
    existing=set()
    if log.exists():
        for line in log.read_text().splitlines():
            d=json.loads(line)
            assert d['checkout']==CHECKOUT and d['model']==MODEL
            existing.add((d['case'],d['kind'],d['rotation'],d['arm']))
    with HTTPServer(('127.0.0.1',0),Provider) as srv:
        srv.active=None
        srv.system_prompt=SYSTEM
        srv.reset_model=True
        srv.max_output=1
        srv.model=loadmodel(model,3)
        thread=threading.Thread(target=srv.serve_forever,daemon=True)
        thread.start()
        try:
            for ix,(case,kind,i,arm,q,expected) in enumerate(todo):
                if (case,kind,i,arm) in existing:continue
                row=reader.read(case)
                assert row['status']=='ready'
                evidence=pack(row['context']) if arm=='compact_pair' else quotation(row['context'],kind)
                prompt=f"Case: {REGISTRY[case]['title']}\nEvidence\n{evidence}\n\nQuestion\n{q}"
                reply=ask(reader.host/'a0lite/__main__.py',srv,prompt)
                assert reader.read(case)==row
                datum=dict(case=case,kind=kind,rotation=i,arm=arm,expected=expected,host=REV,model=MODEL,checkout=CHECKOUT,entry=row['id'],
                    evidence_bytes=len(evidence.encode()),prompt_sha256=hashlib.sha256((SYSTEM+'\n'+prompt).encode()).hexdigest(),
                    correct=reply['response'].strip()==expected,**reply,ended=datetime.now(timezone.utc).isoformat())
                with log.open('a') as f:f.write(json.dumps(datum,sort_keys=True)+'\n')
                print(ix+1,case,arm,flush=True)
        finally:
            srv.shutdown()
            thread.join()

def scores(log):
    rows=list(map(json.loads,log.read_text().splitlines()))
    assert len(rows)==96
    index={(r['case'],r['kind'],r['rotation'],r['arm']):r for r in rows}
    assert len(index)==96
    report={}
    for arm in ('compact_pair','quote'):
        active=[r for r in rows if r['arm']==arm]
        assert all(r['generated']<=1 and r['correct']==(r['response'].strip()==r['expected']) for r in active)
        stable=sum(all(index[c,k,i,arm]['correct'] for i in range(3)) for c in REGISTRY if c!='guide_version' for k in ('current','past'))
        report[arm]=dict(correct=sum(r['correct'] for r in active),robust=stable,
            tokens=round(sum(r['prompt'] for r in active)/len(active),1),
            current=sum(r['correct'] for r in active if r['kind']=='current'),
            past=sum(r['correct'] for r in active if r['kind']=='past'))
    pairs=[(r,index[c,k,i,'quote']) for (c,k,i,arm),r in index.items() if arm=='compact_pair']
    assert len(pairs)==48 and all(a['expected']==b['expected'] and a['entry']==b['entry'] for a,b in pairs)
    report['gains']=sum(not a['correct'] and b['correct'] for a,b in pairs)
    report['losses']=sum(a['correct'] and not b['correct'] for a,b in pairs)
    return report

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser()
    for key in ['repo','store','ledger','host','gguf','log']:
        p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    run(Reader(a.ledger.resolve(),a.repo.resolve(),a.store.absolute(),a.host.resolve()),a.gguf,a.log)
    report=scores(a.log)
    print(report)
    (a.log.parent/'focus_summary.json').write_text(json.dumps(report,indent=2)+'\n')

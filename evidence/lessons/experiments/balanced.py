"""Rotate every available response in the current checkout. See data/reader_plan.md."""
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
from catalog import REGISTRY
from reading import SYSTEM,pack
from assemble import HEAD

BANK=dict(QUESTIONS)
BANK['inferred_project']=[
 ("In the latest trial, the writer omitted the project flag. Which notes were found?", "All three project notes", "None of the notes", "Only the one with a hyphenated name"),
 ("In the contrasting older test, what was missing from each saved note?", "Its project label", "Its timestamp", "The agent profile"),
 ("What happened to the unrelated note while retrieving the three latest examples?", "It stayed hidden", "It was returned in every case", "It became the only result"),
 ("Which repair explains the change?", "Resolving the same project identity on local write and startup", "Deleting old notes before each import", "Requiring absolute paths on every operation"),
]
ARMS=['no_record','compact_pair']

def jobs():
    rng=random.Random(15421)
    pairs=[]
    for case,qs in BANK.items():
        for kind,q in zip(KINDS,qs,strict=True):
            ordering=list(q[1:])
            rng.shuffle(ordering)
            for rotation in range(3):
                options=ordering[rotation:]+ordering[:rotation]
                target='ABC'[options.index(q[1])]
                question=q[0]+'\n'+'\n'.join(f'{k}. {v}' for k,v in zip('ABC',options))
                for arm in ARMS:
                    pairs.append((case,kind,rotation,arm,question,target))
    rng.shuffle(pairs)
    return pairs

def run(reader,gguf,log,threads):
    assert clean(reader.host)==REV and clean(reader.repo)==HEAD
    entry=reader.host/'a0lite/__main__.py'
    existing={}
    if log.exists():
        for line in log.read_text().splitlines():
            row=json.loads(line)
            assert row['model']==MODEL and row['host']==REV and row['checkout']==HEAD
            existing[(row['case'],row['kind'],row['rotation'],row['arm'])]=row
    with HTTPServer(('127.0.0.1',0),Provider) as srv:
        srv.active=None
        srv.system_prompt=SYSTEM
        srv.reset_model=True
        srv.max_output=1
        srv.model=loadmodel(gguf,threads)
        thread=threading.Thread(target=srv.serve_forever,daemon=True)
        thread.start()
        try:
            for i,(case,kind,rotation,arm,q,target) in enumerate(jobs()):
                result=reader.read(case)
                assert result['status']=='ready'
                body=pack(result['context'],arm)
                prompt=f"Case: {REGISTRY[case]['title']}\nEvidence\n{body}\n\nQuestion\n{q}"
                proof=hashlib.sha256((SYSTEM+'\n'+prompt).encode()).hexdigest()
                key=(case,kind,rotation,arm)
                if key in existing:
                    assert existing[key]['prompt_sha256']==proof
                    continue
                reply=ask(entry,srv,prompt)
                again=reader.read(case)
                assert (again['status'],again['id'])==('ready',result['id'])
                item=dict(case=case,kind=kind,rotation=rotation,arm=arm,expected=target,host=REV,model=MODEL,checkout=HEAD,
                          entry=result['id'],evidence_bytes=len(body.encode()),prompt_sha256=proof,
                          correct=reply['response'].strip()==target,**reply,ended=datetime.now(timezone.utc).isoformat())
                with log.open('a') as f:f.write(json.dumps(item,sort_keys=True)+'\n')
                print(i+1,case,arm,round(srv.elapsed,2),flush=True)
        finally:
            srv.shutdown()
            thread.join()

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser()
    for key in ['repo','store','ledger','host','gguf','log']:
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--threads',type=int,default=3)
    a=p.parse_args()
    run(Reader(a.ledger.resolve(),a.repo.resolve(),a.store.absolute(),a.host.resolve()),a.gguf,a.log,a.threads)

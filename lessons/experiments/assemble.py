"""Rehearse the published cases in a new checkout-bound store.

'prepare' imports a selection of replayed history and leaves everything pending.
'finalize-demo' is only for the public local rehearsal. It requires an exact
revision, complete previously inspected results and explicit operator selection.
Never grant approval to a model or to arbitrary unreviewed measurements.
"""
import argparse
from pathlib import Path
import json
import os
from capture import Reader,clean,probes,sha256,write_trial,digest,dump
from catalog import REGISTRY
from identity import KEY
from seed import ROOT,start

HEAD="5074857cc3240a04f89d1b9b59d6df736018c36b"
RESULTS=dict(continuity='note_recalled',inferred_project='inferred_notes_returned',
    local_root='relative_accepted',owner_edit='configured-awaiting-proof',same_name='collision_blocked',
    absent_root='absent_skipped',finder='regular_ignored',host='turn_delivered')

def load(file):return json.loads(file.read_text())

def prepare(reader,directory):
    review=start(reader,directory,load(ROOT/'results/replay.json'))
    identity=load(ROOT/'results/identity.json')['rows']
    frames=[]
    previous=None
    for index in (0,14,15,20):
        r=identity[index]['inferred']
        assert r['probe']==probes(KEY) and r['digest']==digest({k:v for k,v in r.items() if k!='digest'})
        folder=directory/f"{KEY}-{r['revision'][:7]}"
        write_trial(reader,r,folder,'codex-replay',previous,reviewed=True)
        previous=reader.record(folder)
        frames.append(dict(path=folder.name,id=previous,outcome=r['observed'],revision=r['revision']))
    assert frames[1]['outcome']=='project_label_missing' and frames[2]['outcome']=='inferred_notes_returned'
    review[KEY]=dict(frames=frames,contrast=frames[1]['id'])
    dump(directory/'review.json',review)
    print('Historical observations',sum(len(v['frames']) for v in review.values()))

def finalize(reader,directory,current,by,independent):
    assert clean(reader.repo)==HEAD
    review=load(directory/'review.json')
    checked={}
    for case,code in RESULTS.items():
        report=load(current/case/'report.json')
        check=load(independent/case/'report.json')
        assert {k:v for k,v in report.items() if k!='observed_at'}=={k:v for k,v in check.items() if k!='observed_at'}
        proof=load(current/case/'proof.json')
        trial=load(current/case/'trial.json')
        assert report['observed']==code and report['revision']==HEAD and report['ok'] is True
        assert report['probe']==probes(case)
        assert proof['report']==sha256(current/case/'report.json')
        assert trial['receipt']==sha256(current/case/'proof.json')
        assert trial['previous']==review[case]['frames'][-1]['id']
        assert trial['guidance']==REGISTRY[case]['lesson'] and trial['observed']==REGISTRY[case]['after']
        checked[case]=report
    out={}
    for case,report in checked.items():
        prior=review[case]
        old=prior['frames'][-1]['id']
        folder=directory/f"{case}-{HEAD[:7]}"
        trial=write_trial(reader,report,folder,'codex-local',old,reviewed=True)
        assert trial['receipt']==load(current/case/'trial.json')['receipt']
        ident=reader.record(folder)
        pending=reader.read(case)
        assert pending['status']=='pending_review' and pending['context']=='' and pending['comparison']=='repeated'
        reader.approve(folder,case,ident,by,prior['contrast'])
        fresh=reader.read(case)
        assert fresh['status']=='ready' and fresh['checkout']==HEAD
        packet=json.loads(fresh['context'])
        assert packet['current']['id']==ident and packet['current']['outcome']=='worked'
        assert packet['historical_contrast_only']['id']==prior['contrast']
        assert packet['historical_contrast_only']['outcome']=='failed'
        out[case]=dict(id=ident,prior=old,receipt=trial['receipt'],contrast=prior['contrast'],
            history_count=len(prior['frames'])+1,review_due=fresh['review_due'],expires=fresh['expires'],
            measurement=report['observed'],tested_at=report['observed_at'],bytes=fresh['used_bytes'],
            watch=trial['watch'],probe=report['probe'],current=report['revision'],host=report['host_revision'])
    dump(directory/'finalized.json',out)
    print('Ready',len(out),'Entries',sum(item['history_count'] for item in out.values()))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['prepare','finalize-demo'])
    for key in ['repo','store','ledger','host','evidence']:
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--current',type=Path)
    p.add_argument('--repeat',type=Path)
    p.add_argument('--reviewer')
    a=p.parse_args()
    r=Reader(a.ledger.resolve(),a.repo.resolve(),a.store.absolute(),a.host.resolve())
    if a.action=='prepare':
        prepare(r,a.evidence.absolute())
    elif a.current and a.repeat and a.reviewer:
        finalize(r,a.evidence.absolute(),a.current,a.reviewer,a.repeat)
    else:
        p.error("provide the two reviewed measurement directories and a reviewer label")

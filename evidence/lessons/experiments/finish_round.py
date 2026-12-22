"""Inspect two fresh reruns after an actual guide change. Only for this local public rehearsal."""
import argparse
import json
import os
from pathlib import Path

from assemble import RESULTS,load
from capture import Reader, REGISTRY,clean,probes,sha256,write_trial,dump
from guide_version import DEFINITION,KEY

REV='2c34f6e2d9a06b7ba1e6d0120427fc31e8a58659'

def finalize(reader,directory,now,repeat,reviewer,out):
    assert clean(reader.repo)==REV and reviewer
    review=load(directory/'review.json')
    last=load(directory/'finalized.json')
    reports={}
    for case,code in RESULTS.items():
        r=load(now/case/'report.json')
        twice=load(repeat/case/'report.json')
        assert {k:v for k,v in r.items() if k!='observed_at'}=={k:v for k,v in twice.items() if k!='observed_at'}
        assert r['revision']==REV and r['probe']==probes(case) and r['observed']==code and r['ok']
        assert reader.read(case)['status']=='recheck_revision' and reader.read(case)['context']==''
        assert reader.read(case,allow=True)['status']=='unchanged_inputs'
        assert load(now/case/'trial.json')['previous']==last[case]['id']
        reports[case]=r
    version=reader.read(KEY)
    assert version['comparison']=='reversed' and version['status']=='pending_review'
    investigate=reader.run('investigate','--lesson',KEY)
    assert investigate['review']=='watched_inputs'
    contrast=investigate['previous']
    current=directory/(KEY+'-'+REV[:7])
    reader.approve(current,KEY,version['id'],reviewer,contrast)
    for case,report in reports.items():
        folder=directory/(case+'-'+REV[:7])
        trial=write_trial(reader,report,folder,'codex-local',last[case]['id'],reviewed=True)
        assert trial['receipt']==sha256(now/case/'proof.json')
        assert trial['guidance']==REGISTRY[case]['lesson']
        ident=reader.record(folder)
        held=reader.read(case)
        assert held['comparison']=='repeated' and held['status']=='pending_review' and held['context']==''
        reader.approve(folder,case,ident,reviewer,review[case]['contrast'])
    REGISTRY[KEY]=DEFINITION
    inventory={}
    for k in REGISTRY:
        item=reader.read(k)
        source=json.loads(item['context'])
        history=reader.run('history','--lesson',k)['attempts']
        assert item['status']=='ready' and source['current']['revision']==REV
        assert source['historical_contrast_only']['outcome']=='failed'
        assert source['current']['outcome']=='worked'
        assert item['used_bytes']==len(item['context'].encode())
        inventory[k]={'records':len(history),'id':item['id'],'review_due':item['review_due'],'expires':item['expires'],
                      'comparison':item['comparison'],'bytes':item['used_bytes'],'source':source,
                      'watch':history[0]['entry']['evidence']['trial']['watch']}
    assert sum(item['records'] for item in inventory.values())==50
    dump(out,dict(revision=REV,lessons=inventory,version_investigation=investigate))
    print('Ready',len(inventory),'Entries',sum(x['records'] for x in inventory.values()))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['repo','store','ledger','host','evidence','current','repeat','out']:
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--reviewer',required=True)
    a=p.parse_args()
    finalize(Reader(a.ledger.resolve(),a.repo.resolve(),a.store.absolute(),a.host.resolve()),a.evidence,a.current,a.repeat,a.reviewer,a.out)

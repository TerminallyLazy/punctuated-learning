"""Load selected public examples into a *new, disposable* source-bound ledger.

Captured test times are never rewritten. A receipt cannot grant approval.
Use approve_demo only for the supplied public rehearsal after inspecting results.
"""
import argparse
from pathlib import Path
import json
import os

from capture import Reader, clean, digest, dump, probes, write_trial
from catalog import CASES
from checks import HOSTS

ROOT=Path(__file__).resolve().parents[1]
BASE=(ROOT/'data/history.txt').read_text().splitlines()[-1]

def samples(doc,case):
    rows=[r for r in doc['checks'] if r['case']==case]
    if case=='host':
        rows=[r for r in rows if r['host']=='0.19.0' or r['revision'].startswith('65494a6')]
    points={0,len(rows)-1}
    for i in range(1,len(rows)):
        if rows[i-1]['observed']!=rows[i]['observed']:
            points.update((i-1,i))
    # Keep the observation on each side of a change and the last fresh check.
    return [rows[i] for i in sorted(points)]

def curated(reader,folder,doc,case,previous=None,watch=None):
    frames=[]
    failed=None
    for row in samples(doc,case):
        assert row['probe']==probes()
        assert row['digest']==digest({k:v for k,v in row.items() if k!='digest'})
        report=dict(row,observed_at=doc['ended'])
        project_folder=folder/f"{case}-{row['revision'][:7]}-{row.get('host','cli')}"
        write_trial(reader,report,project_folder,'codex-replay',previous,files=watch,reviewed=True)
        previous=reader.record(project_folder)
        if not row['ok']:failed=previous
        frames.append({'path':project_folder.name,'id':previous,'outcome':row['observed'],'revision':row['revision']})
    return frames,failed

def start(reader,evidence,doc):
    assert clean(reader.host)==HOSTS['0.19.0']
    clean(reader.repo)
    evidence.mkdir(mode=0o700)
    reader.run('init')
    review={}
    for case in CASES:
        frames,failed=curated(reader,evidence,doc,case)
        assert failed
        review[case]={'frames':frames,'contrast':failed}
    dump(evidence/'selected.json',review)
    return review

def approve_demo(reader,evidence,review):
    summary=[]
    for case in CASES:
        entry=review[case]
        frame=entry['frames'][-1]
        folder=evidence/frame['path']
        assert reader.read(case)['status']=='pending_review'
        reader.approve(folder,case,frame['id'],'codex-local-review',entry['contrast'])
        context=reader.read(case)
        assert context['status']=='ready' and 0<context['used_bytes']<=6000
        data=json.loads(context['context'])
        assert data['historical_contrast_only']['outcome']=='failed'
        assert data['current']['outcome']=='worked'
        assert data['current']['id']==frame['id']
        summary.append(dict(case=case,records=len(entry['frames']),packet_bytes=context['used_bytes'],current=frame['id'],contrast=entry['contrast']))
    return summary

if __name__=='__main__':
    if not __debug__: raise RuntimeError("Enable assertions")
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--store',type=Path,required=True)
    p.add_argument('--ledger',type=Path,required=True)
    p.add_argument('--host',type=Path,required=True)
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--replay',type=Path,default=ROOT/'results/replay.json')
    args=p.parse_args()
    reader=Reader(args.ledger.resolve(),args.repo.resolve(),args.store.absolute(),args.host.resolve())
    result=start(reader,args.evidence.absolute(),json.loads(args.replay.read_text()))
    print('Pending observations',sum(len(x['frames']) for x in result.values()))
    print('Series',len(result))

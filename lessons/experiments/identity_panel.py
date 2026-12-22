"""Separate follow-up after the first replay. Every project spelling and flag has its own fresh root."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
from build_history import ROOT
from capture import sha256,probes,digest
from identity import KEY,NAMES,single,check_inferred

def run(build,path):
    commits=json.loads((build/'builds.json').read_text())
    def observe(c):
        binary=build/'bin'/c['revision'][:7]
        assert sha256(binary)==c['sha256']
        explicit=[single(binary,name,True) for name in NAMES]
        implicit=check_inferred(binary)
        assert implicit['ok'] is not None
        report=dict(case=KEY,binary=c['sha256'],revision=c['revision'],version=c['version'],
            host_revision=None,observed_at=datetime.now(timezone.utc).isoformat(),probe=probes(KEY),**implicit)
        report['digest']=digest(report)
        return dict(explicit=explicit,inferred=report)
    with ThreadPoolExecutor(max_workers=2) as pool:
        data=list(pool.map(observe,commits))
    counts={}
    for name,fn in [('explicit',lambda row:row['explicit']),('inferred',lambda row:row['inferred']['details'])]:
        counts[name]=sum(d['found'] for row in data for d in fn(row))
    counts['changed_with_flag']=sum(a['found']!=b['found'] for row in data for a,b in zip(row['explicit'],row['inferred']['details']))
    print(counts)
    path.write_text(json.dumps(dict(counts=counts,names=NAMES,rows=data),indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    if not __debug__:raise RuntimeError("enable assertions")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('build',type=Path)
    p.add_argument('--out',type=Path,default=ROOT/'results/identity.json')
    a=p.parse_args()
    run(a.build.resolve(),a.out)

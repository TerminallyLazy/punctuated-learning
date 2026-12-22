"""One real editorial error found while running this workload. No model or PR text decides the result."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import subprocess
import tomllib
from capture import Reader,clean,git,sha256,write_trial
from catalog import REGISTRY
from seed import ROOT

KEY='guide_version'
GUIDE='docs/protocol/repository-lessons.md'
CLAIM='Two revisions identified as 0.15.14 behaved differently.'
DEFINITION={
    'title':'Version labels in the operator guide','pr':74,'watch':[GUIDE],
    'tried':'Compared the two version labels in the operator guide with Cargo manifests and two rebuilt historical CLI binaries.',
    'before':'The draft described the transition as two builds of 0.15.14. The actual binaries reported 0.15.13 and 0.15.14.',
    'after':'The corrected guide and both Cargo manifests agree with the measured CLI versions for 31d7aaf and 86b4cc0.',
    'why':'The draft treated the candidate version in the PR description as evidence of the earlier version. The two binary reports distinguish the revisions.',
    'lesson':'Check each historical binary and its Cargo manifest before describing a version transition. Preserve the commit IDs even when version labels coincide.',
    'terms':['operator guide','versions','releases','build identity','Cargo.toml']
}

def measure(repo,build):
    revision=clean(repo)
    manifest=json.loads((build/'builds.json').read_text())
    data=[]
    for n in (14,15):
        row=manifest[n]
        sha=row['revision']
        assert sha==(ROOT/'data/history.txt').read_text().splitlines()[n]
        binary=build/'bin'/sha[:7]
        assert sha256(binary)==row['sha256']
        cargo=tomllib.loads(git(repo,'show',sha+':Cargo.toml'))['workspace']['package']['version']
        actual=subprocess.check_output([binary,'--version'],text=True).strip()
        assert actual=='tree-ring '+cargo and row['version']==cargo
        data.append(dict(commit=sha,binary=row['sha256'],version=cargo))
    correct=f"In this replay 31d7aaf reported {data[0]['version']} and 86b4cc0 reported {data[1]['version']}."
    guide=' '.join(git(repo,'show',revision+':'+GUIDE).split())
    assert data[0]['version']!=data[1]['version']
    if CLAIM in guide and correct not in guide: ok=False
    elif correct in guide and CLAIM not in guide: ok=True
    else:raise RuntimeError('Unfamiliar wording requires a new check. No inference was made.')
    return dict(case=KEY,revision=revision,host_revision=None,observed_at=datetime.now(timezone.utc).isoformat(),
                ok=ok,probe=sha256(Path(__file__)),observed='versions_agree' if ok else 'version_claim_wrong',
                version_checks=data,checked_sentence=correct if ok else CLAIM)

def add_note(reader,build,evidence):
    REGISTRY[KEY]=DEFINITION
    report=measure(reader.repo,build)
    prior=reader.read(KEY)
    if report['ok']:
        assert prior['status']=='changed_inputs'
    else:assert prior['status']=='missing'
    dest=evidence/(KEY+'-'+report['revision'][:7])
    trial=write_trial(reader,report,dest,'codex-audit',prior.get('id'),reviewed=True)
    trial['source']=GUIDE+' @ '+report['revision'][:12]
    (dest/'trial.json').write_text(json.dumps(trial,indent=2)+'\n')
    ident=reader.record(dest)
    pending=reader.read(KEY)
    assert pending['status']=='pending_review' and pending['context']==''
    print(json.dumps(dict(stage='recorded',id=ident,revision=report['revision'],measurement=report['observed'],comparison=pending['comparison'],previous=prior.get('id')),indent=2))

if __name__=='__main__':
    if not __debug__:raise RuntimeError("enable assertions")
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['repo','store','ledger','evidence','build']:
        p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    add_note(Reader(a.ledger.resolve(),a.repo.resolve(),a.store.absolute()),a.build.resolve(),a.evidence.absolute())

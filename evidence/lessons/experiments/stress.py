"""Real binaries, one deliberately introduced bug, no modifications to the source checkout."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import os
import subprocess
import tempfile
from capture import Reader,WRITER,clean,observe,write_trial,git
from catalog import CASES,ACT
from seed import BASE,ROOT,curated

KEY='continuity'
ORIGINAL='event.project = request.project;'
BUG="""event.project = request.project.map(|p| p.replace('-', "_"));"""

def commit(repo,name):
    subprocess.run(['git','-C',repo,'add','--all'],check=True)
    subprocess.run(['git','-C',repo,'-c','user.name=Replay fixture','-c','user.email=fixture@example.invalid',
                    '-c','core.hooksPath=/dev/null','-c','commit.gpgsign=false','commit','-qm',name],check=True)

def build(repo,cache):
    env=dict(os.environ,CARGO_TARGET_DIR=str(cache),CARGO_INCREMENTAL='0',CARGO_PROFILE_DEV_DEBUG='0',CARGO_BUILD_JOBS='2')
    # A different checkout of the same crate version can have earlier source mtimes.
    # Force all local crates to rebuild. The dependency cache can be reused.
    for path in (repo/'crates').rglob('*.rs'):path.touch()
    subprocess.run(['cargo','build','--locked','-p','tree-ring-memory-cli','--bin','tree-ring'],cwd=repo,env=env,check=True)
    return cache/'debug/tree-ring'

def record_packet(row):
    return {k:row[k] for k in ('status','code_status','changed_paths','comparison','used_bytes','id') if k in row}

def run(src,ledger,cache,base,doc):
    repo=base/'Copy with spaces'
    subprocess.run(['git','clone','-q','--no-local','--no-checkout',src,repo],check=True)
    git(repo,'switch','-q','--detach',BASE)
    reader=Reader(ledger,repo,base/'private')
    reader.run('init')
    baseline=CASES[KEY]['watch']
    history,prior_fail=curated(reader,base,doc,KEY,watch=baseline)
    last=history[-1]
    reader.approve(base/last['path'],KEY,last['id'],'codex-local-review',prior_fail)
    latest=last['id']
    assert reader.read(KEY)['status']=='ready'
    out=[]
    watch=list(baseline)
    for n,(name,relative) in enumerate([('Documentation only','README.md'),('Watched comment',ACT+'preflight.rs'),
            ('Missed writer dependency',WRITER),('Restored writer',WRITER)]):
        target=repo/relative
        old=target.read_text()
        if n==0:new=old+'\nLocal replay fixture.\n'
        elif n==1:new=old+'\n// Local comment-only replay fixture.\n'
        elif n==2:
            assert old.count(ORIGINAL)==1
            new=old.replace(ORIGINAL,BUG)
        else:
            assert old.count(BUG)==1
            new=old.replace(BUG,ORIGINAL)
        target.write_text(new)
        dirty=reader.read(KEY)
        assert dirty['context']=='' and dirty['status'] in ('dirty_checkout','changed_inputs')
        commit(repo,name)
        rev=clean(repo)
        strict=reader.read(KEY)
        carried=reader.read(KEY,allow=True)
        assert strict['context']=='' and strict['status']==['recheck_revision','changed_inputs','recheck_revision','changed_inputs'][n]
        assert carried['status']==['unchanged_inputs','changed_inputs','unchanged_inputs','changed_inputs'][n]
        cli=build(repo,cache)
        report=observe(KEY,repo,cli)
        assert report['ok']==(n!=2),report
        evidence=base/f'replay-{n}'
        trial=write_trial(reader,report,evidence,'codex-counterexample',latest,files=watch)
        trial['source']='local controlled writer experiment'
        if n==2:
            trial['why']='The writer now replaces hyphens with underscores in stored project labels. The reader still selects the original label.'
            trial['basis']='hypothesis'
            trial['guidance']='Inspect the saved and requested project labels before changing the reader.'
        if n==3:
            trial['why']='Only the project-label transformation was reversed. The probe again returned the intended note and withheld the decoy.'
            trial['basis']='controlled_test'
            trial['guidance']='Check the writer as well as the reader when following a project across workflows.'
        (evidence/'trial.json').write_text(json.dumps(trial))
        next_id=reader.record(evidence)
        queued=reader.read(KEY)
        assert queued['status']=='pending_review' and queued['context']==''
        assert queued['comparison']==('repeated' if n<2 else 'reversed')
        investigation=reader.run('investigate','--lesson',KEY)
        assert investigation['review']==['no_comparable_reversal','no_comparable_reversal','unwatched_inputs','watched_inputs'][n]
        assert not investigation['applied']
        if n==2:
            assert investigation['suggested_watch']==[WRITER]
            # Explicitly accept this suggestion in the disposable experiment.
            # Take a fresh measurement with the expanded evidence manifest.
            watch=watch+investigation['suggested_watch']
            confirmation=observe(KEY,repo,cli)
            assert confirmation['ok']==False and confirmation['observed']==report['observed']
            evidence=base/'writer-recheck'
            fresh=write_trial(reader,confirmation,evidence,'codex-counterexample',next_id,files=watch)
            for key in ('why','basis','source','guidance'):fresh[key]=trial[key]
            (evidence/'trial.json').write_text(json.dumps(fresh))
            next_id=reader.record(evidence)
            assert reader.read(KEY)['comparison']=='repeated'
        reader.approve(evidence,KEY,next_id,'codex-local-review',latest if n>=2 else prior_fail)
        approved=reader.read(KEY)
        packet=json.loads(approved['context'])
        assert approved['status']=='ready' and packet['current']['outcome']==trial['outcome']
        if n==2:
            assert packet['historical_contrast_only']['outcome']=='worked'
            assert CASES[KEY]['lesson'] not in approved['context']
        out.append(dict(name=name,path=relative,revision=rev,previous=latest,check=report,watch_after=watch,investigation=investigation,confirmation=confirmation if n==2 else None,
                        dirty=record_packet(dirty),strict=record_packet(strict),opt_in=record_packet(carried),
                        recorded=record_packet(queued),approved=record_packet(approved),
                        reason=trial['why'],basis=trial['basis'],advice=packet['guidance']))
        latest=next_id
        print(name,strict['status'],carried['status'],report['observed'],queued['comparison'],flush=True)
    reader.run('withdraw','--lesson',KEY,'--expected',latest)
    gone=reader.read(KEY)
    assert gone['status']=='withdrawn' and gone['context']==''
    rows=reader.run('history','--lesson',KEY)['attempts']
    assert len(rows)==1 and 'entry' not in rows[0]
    return dict(base=BASE,case=KEY,deliberate=True,started_from='Historical continuity probes',before=ORIGINAL,after=BUG,
                steps=out,withdrawal=record_packet(gone),ended=datetime.now(timezone.utc).isoformat())

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser()
    for key in ['repo','ledger','cache']:
        p.add_argument('--'+key,required=True,type=Path)
    p.add_argument('--out',type=Path,default=ROOT/'results/stress.json')
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        result=run(a.repo.resolve(),a.ledger.resolve(),a.cache.resolve(),Path(tmp).resolve(),json.loads((ROOT/'results/replay.json').read_text()))
    a.out.write_text(json.dumps(result,indent=2)+'\n')

"""Test the external delivery gate through real CLI calls and isolated a0lite turns."""
import argparse
from pathlib import Path
import json
import subprocess
import tempfile
from capture import Reader,write_trial,observe,clean
from handoff import answer
from stress import build,commit,ROOT
from assemble import HEAD

CASE='finder'
QUESTION='What happened to a regular .DS_Store in the latest test, and what happened to a symlink of that name?'

def experiment(a,tmp):
    repo=tmp/'repo'
    subprocess.run(['git','clone','-q','--no-local','--no-checkout',a.repo.resolve(),repo],check=True)
    subprocess.run(['git','-C',repo,'switch','-q','--detach',HEAD],check=True)
    assert clean(repo)==HEAD
    reader=Reader(a.ledger.resolve(),repo,tmp/'ledger',a.host.resolve())
    reader.run('init')
    turns=[]
    def ask(stage,expected):
        r=answer(reader,CASE,QUESTION,a.gguf,threads=2)
        print(stage,r['status'],r['model_calls'],flush=True)
        assert r['status']==expected
        assert r['model_calls']==int(expected=='ready')
        if expected!='ready':
            assert r['context_bytes']==0 and 'model_answer' not in r and 'observed' not in r
        turns.append(dict(stage=stage,**r))
    def test(name,previous=None):
        evidence=tmp/name
        report=observe(CASE,repo,build(repo,a.cache.resolve()))
        assert report['ok'] and report['observed']=='regular_ignored'
        write_trial(reader,report,evidence,'codex-local',previous,reviewed=True)
        return reader.record(evidence),evidence
    ask('Before capture','missing')
    first,folder=test('initial')
    ask('Recorded, waiting for review','pending_review')
    reader.approve(folder,CASE,first,'codex-local-review')
    ask('Approved','ready')
    path=repo/'crates/tree-ring-memory-cli/src/activation/manifest.rs'
    before=path.read_text()
    path.write_text(before+'\n// Controlled replay, comment only.\n')
    ask('Changed watched file','changed_inputs')
    commit(repo,'Fixture comment')
    ask('Committed edit','changed_inputs')
    path.write_text(before)
    commit(repo,'Undo fixture comment')
    ask('Same watched bytes at an untested commit','recheck_revision')
    last,folder=test('recheck',first)
    ask('Retested, waiting for review','pending_review')
    reader.approve(folder,CASE,last,'codex-local-review')
    ask('Reapproved','ready')
    reader.run('withdraw','--lesson',CASE,'--expected',last)
    ask('Withdrawn','withdrawn')
    return dict(case=CASE,question=QUESTION,turns=turns,model_calls=sum(r['model_calls'] for r in turns))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser()
    for field in ['repo','ledger','host','gguf','cache']:
        p.add_argument('--'+field,type=Path,required=True)
    p.add_argument('--out',type=Path,default=ROOT/'results/handoff.json')
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        result=experiment(a,Path(tmp).resolve())
    a.out.write_text(json.dumps(result,indent=2)+'\n')

"""Matched current-only ablation requested by the independent review, after the two-arm run."""
from pathlib import Path
import argparse
import json
import hashlib
import os
from capture import Reader,clean
from assemble import HEAD
import balanced
from reading import pack,SYSTEM
from catalog import REGISTRY
from seed import ROOT

def prepare(reader,folder):
    assert clean(reader.repo)==HEAD
    review=json.loads((folder/'review.json').read_text())
    live=json.loads((folder/'finalized.json').read_text())
    reader.run('init')
    for case in REGISTRY:
        for item in review[case]['frames']:
            assert reader.record(folder/item['path'])==item['id']
        path=folder/(case+'-'+HEAD[:7])
        trial=reader.record(path)
        assert trial==live[case]['id']
        reader.approve(path,case,trial,'codex-local-review',review[case]['contrast'])

def validate(reader):
    records={(d['case'],d['kind'],d['rotation'],d['arm']):d for d in map(json.loads,(ROOT/'results/balanced.jsonl').read_text().splitlines())}
    checked={c:reader.read(c) for c in REGISTRY}
    for c,k,i,arm,q,expected in balanced.jobs():
        record=records.pop((c,k,i,arm))
        assert checked[c]['status']=='ready' and checked[c]['id']==record['entry']
        evidence=pack(checked[c]['context'],arm)
        prompt=f"Case: {REGISTRY[c]['title']}\nEvidence\n{evidence}\n\nQuestion\n{q}"
        assert record['prompt_sha256']==hashlib.sha256((SYSTEM+'\n'+prompt).encode()).hexdigest()
        assert record['expected']==expected
    assert not records

if __name__=='__main__':
    if not __debug__:raise RuntimeError("enable assertions")
    p=argparse.ArgumentParser()
    for key in ['repo','store','ledger','evidence','host','gguf','log']:
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--prepare',action='store_true')
    a=p.parse_args()
    os.umask(0o077)
    r=Reader(a.ledger.resolve(),a.repo.resolve(),a.store.absolute(),a.host.resolve())
    if a.prepare:prepare(r,a.evidence)
    validate(r)
    print('Verified all 192 earlier prompt hashes at the original commit.',flush=True)
    balanced.ARMS=['current_only']
    balanced.run(r,a.gguf,a.log,2)

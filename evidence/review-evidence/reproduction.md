# Checking the Tree Ring review

[Consolidated review](../consolidated_review_report.md) · [Approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · 21 December 2026

**Five small tests isolate decisions made by existing Python code.** These were run by the review lead with simulated inputs. They neither build Tree Ring nor ask a model to choose a test. A pass here reproduces the behavior being reviewed. It does not certify that a proposed change works.

Use a Unix shell at the workspace root or extracted packet root. Run each block separately from that root. Python 3.12.14 was used with assertions enabled. The five tests use the standard library and archived code. Read the commands before running them. The final Git check needs a complete checkout.

## Input integrity

The approved design and its 67 links to distinct files are pinned in [inputs.sha256](inputs.sha256). The [reading list](linked-files.txt) uses the original machine’s absolute paths. The checksums use relative paths. The runner’s two copies of `checks.py` matched byte for byte. Preserve the research material as a baseline.

~~~bash
set -eu
sha256sum --quiet -c review-evidence/inputs.sha256
(cd lessons && sha256sum --quiet -c MANIFEST.sha256)
cmp lessons/experiments/checks.py Tree-Ring-Memory/scripts/repository_lessons/checks.py
python3 -B -c 'assert __debug__, "Python assertions must be enabled"'
~~~

## 1. Finder distinguishes ordinary failure but loses the link failure

**Z2 · I1** · The test feeds controlled process returns to the [same fixture](../lessons/experiments/checks.py) used by the [boundary runner](../lessons/experiments/boundary.py). It simulates startup and the metadata file. It never starts Tree Ring or makes a link. This is evidence about classification, not evidence of a defect in Tree Ring’s handling of real links.

~~~bash
(
set -e
cd lessons/experiments
python3 -B - <<'PY'
from types import SimpleNamespace as R
from unittest.mock import MagicMock,patch
import boundary,checks
ok=R(returncode=0,stdout='{"state":"active"}',stderr='')
refused=R(returncode=2,stdout='',stderr='activation preflight storage unavailable')
missing=R(returncode=7,stdout='',stderr='test setup unavailable')
def probe(regular,control):
 def simulated(*args):
  fixture=MagicMock()
  metadata=fixture.root.__truediv__.return_value
  metadata.read_bytes.return_value=b'metadata'
  fixture.call.side_effect=[ok,regular,control]
  return checks.Fixture.finder(fixture)
 with patch.multiple(boundary,clean=lambda x:'test',sha256=lambda x:'fake',fingerprint=lambda x:'fixture',status=lambda c:{'regular':'active'},check=simulated):
  result=boundary.observe(boundary.FINDER,None,None)
  return result['observed'],result['ok'],[v['passed'] for v in result['tests']]
for name,reg,last,expected in [('expected refusal',ok,refused,True),('regular startup failure',refused,refused,False),('unexpected acceptance of control',ok,ok,None),('missing prerequisite',ok,missing,None)]:
 r=probe(reg,last)
 assert r[1] is expected
 print(name,r)
PY
)
~~~

Observed output

~~~text
expected refusal ('all_passed', True, [{'status': True, 'startup': True, 'link': True}, {'status': True, 'startup': True, 'link': True}])
regular startup failure ('missed_startup', False, [{'status': True, 'startup': False, 'link': True}, {'status': True, 'startup': False, 'link': True}])
unexpected acceptance of control ('probe_unavailable', None, [])
missing prerequisite ('probe_unavailable', None, [])
~~~

## 2. Which host a current lesson can use

**Z1 · I3** · The test starts from an archived envelope and substitutes a key, host ID, clock and Git responses. It calls the [recipient validator](../lessons/experiments/recipient.py) eight times, once per row and mode. “Admitted” means this validation step would permit that envelope. It says nothing about generation or the availability of a live lesson.

~~~bash
(
set -e
cd lessons/experiments
python3 -B - <<'PY'
from unittest.mock import patch
from test_recipient import fixture,Clock,wrap,REPAIRED
from recipient import validate,HOSTS,HOST_KEYS
from quote_reader import eligible,extract
out=[]
for key,measured in HOST_KEYS.items():
 for fixed in ('0.10.1','0.19.0'):
  modes=[]
  for model in [False,True]:
   row,doc=fixture("host")
   for obj in (row,doc):obj.update(lesson=key,check='trm.'+key)
   doc["historical_contrast_only"]=None
   doc["current"]["host_revision"]=HOSTS[measured]
   with patch('recipient.clean', side_effect=lambda name:REPAIRED if name=='repo' else HOSTS[fixed]),patch('recipient.datetime',Clock):
    try:
     ok=validate(wrap(row,doc),key,'repo','host',model=model)
    except (AssertionError,ValueError):
     result='blocked'
    else:
     assert ok==doc
     result='admitted'
    assert (result=='admitted') == (measured==fixed and (not model or fixed=='0.19.0'))
   modes.append(result)
  out.append((key,fixed,*modes))
print("Validator only, synthetic envelopes, fixed clock, no model or live store")
print("key/current host/direct validation/model validation")
for r in out:print(*r)
PY
)
~~~

Observed output

~~~text
Validator only, synthetic envelopes, fixed clock, no model or live store
key/current host/direct validation/model validation
plugin_0101 0.10.1 admitted blocked
plugin_0101 0.19.0 blocked blocked
plugin_0190 0.10.1 blocked blocked
plugin_0190 0.19.0 admitted admitted
~~~

## 3. Two ways to ask for both periods

**Z3** · The [wrapper](../lessons/live.py) receives the same current record twice, with no historical comparison selected. The test replaces the reader and Git data. The path to live.py is a placeholder for the mocked reader. The check observes output flags and process return values only. A selected comparison that later expires follows a different path.

~~~bash
(
set -e
cd lessons
python3 -B - <<'PY'
from unittest.mock import patch,MagicMock
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import os,sys
import live
from test_recipient import fixture,Clock,wrap,REPAIRED
from quote_reader import eligible
row,packet=fixture("finder")
packet['historical_contrast_only']=None
assert not eligible(packet,'both')
reader=MagicMock()
reader.read.return_value=wrap(row,packet)
for args in [[],['--field','observed']]:
 log=StringIO()
 with patch.dict(os.environ,TRM_STORE=str(Path.cwd()),TRM_LEDGER=str(Path('live.py').absolute())),patch('live.Reader',return_value=reader),patch('recipient.clean',return_value=REPAIRED),patch('recipient.datetime',Clock),patch.object(sys,'argv',['live.py','show','finder','--time','both',*args]),redirect_stdout(log):
  rc=live.main()
 s=log.getvalue()
 outcome=(rc, 'Guidance' in s,'no_reviewed_contrast' in s)
 assert outcome==((2,False,True) if args else (0,True,False))
 print('both',args,'exit, guidance, no_reviewed_contrast',outcome)
PY
)
~~~

Observed output

~~~text
both [] exit, guidance, no_reviewed_contrast (0, True, False)
both ['--field', 'observed'] exit, guidance, no_reviewed_contrast (2, False, True)
~~~

## 4. A missing count after handoff

**I2** · The [selector](../lessons/experiments/quote_reader.py) runs with a stubbed model, gate, server, token length and sender. The stub records entry before simulating a response or exception. Columns after the status give the wrapper’s model-call count and evidence-byte count. The 520 bytes belong to the synthetic fixture. An exception leaves both counts unknown in this output. The separate [archived timing test](../lessons/results/quote_inflight.json) observed 386 evidence bytes at a provider before a late hold. This simulation makes no network calls and cannot establish provider receipt.

~~~bash
(
set -e
cd lessons/experiments
python3 -B - <<'PY'
import runpy,sys,json
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import MagicMock,patch
from test_recipient import fixture,wrap
r,p=fixture('finder')
row=wrap(r,p)
argv=['quote_reader.py','--case','finder']
for k in ('repo','store','ledger','host','gguf'):
 argv+=['--'+k,'.']
for mode in ('normal','changed','provider_error','validation_error'):
 calls=[]
 def fake_send(entry,server,prompt):
  assert prompt
  calls.append(1)
  if mode=='provider_error':
   raise RuntimeError('simulated failure after handoff')
  return dict(prompt=128,generated=1,response='A')
 def checked(reader,case):
  if calls:
   if mode=='changed':return dict(row,status='suspended'),None
   if mode=='validation_error':raise ValueError('simulated final validation error')
  return row,p
 mockmodel=MagicMock()
 mockmodel.n_ctx.return_value=2048
 out=StringIO()
 with patch('http.server.HTTPServer',MagicMock()),patch('handoff.gate',checked),patch('recipient.length',return_value=128),patch('isolated.ask',fake_send),patch('isolated.loadmodel',return_value=mockmodel),patch.object(sys,'argv',argv),patch.object(sys,'stdin',StringIO('What happened?')),redirect_stdout(out):
  try:runpy.run_path('quote_reader.py',run_name='__main__')
  except SystemExit as e:assert e.code==(0 if mode=='normal' else 2)
 res=json.loads(out.getvalue())
 assert len(calls)==1 and ('quotes' in res)==(mode=='normal')
 assert res['model_calls']==(None if mode.endswith('error') else 1)
 print(mode,'stub receipts',len(calls),res['status'],res['model_calls'],res['context_bytes'],'answer released','quotes' in res)
PY
)
~~~

Observed output

~~~text
normal stub receipts 1 ready 1 520 answer released True
changed stub receipts 1 changed_after_delivery 1 520 answer released False
provider_error stub receipts 1 reader_error None None answer released False
validation_error stub receipts 1 reader_error None None answer released False
~~~

## 5. When the capture runner assigns the measurement time

**D1** · This test runs the actual [capture function](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) with a fake clock, checkout checks and test result. It puts a marker in the interval between receiving an outcome and asking the clock for a timestamp. The marker represents a possible stop at that point. This verifies the order in Python. No ledger was opened, no stop was committed and no result was approved.

~~~bash
(
set -e
cd Tree-Ring-Memory/scripts/repository_lessons
python3 -B - <<'PY'
from unittest.mock import patch
from datetime import datetime, timezone
import capture
events = []
def result(*args):
    events.append('fixture returned its outcome')
    return {'ok': True, 'observed': 'fixture'}
def clean(*args):
    if events:
        events.append('simulated stop during final source check')
    return 'unchanged'
class Clock:
    @classmethod
    def now(cls, tz):
        events.append('runner requested observed_at')
        return datetime(2026,12,21,12,0,2,tzinfo=timezone.utc)
with patch.multiple(capture, check=result, clean=clean, datetime=Clock,
                    sha256=lambda _: 'binary', probes=lambda _: 'check'):
    report = capture.observe('continuity', None, None)
assert events == ['fixture returned its outcome',
                  'simulated stop during final source check',
                  'runner requested observed_at']
print(*events, sep=' -> ')
print('report timestamp',report['observed_at'])
PY
)
~~~

Observed output

~~~text
fixture returned its outcome -> simulated stop during final source check -> runner requested observed_at
report timestamp 2026-12-21T12:00:02+00:00
~~~

The [store](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) checks the timestamp on record and approval at lines 312 and 400. Suspension keeps the same ID at lines 357–374. A later timestamp by itself cannot prove a fresh start. The [trusted operator](../lessons/operator.md#stop-advice-before-a-risky-recheck) must discard overlapping work and wait for a confirmed hold before starting a fresh run.

## Cross-check the historical evidence

The following checks were run against `3ad0746213952b8d98fb5f0e093b47f9cb843025` with tree `e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527`. The manifest covered 156 files. All 12 synthetic recipient tests passed. The archive audit reconstructed 598 prompts, including the 54 first-test choices on six edits. The writer rehearsal inspected saved records, and the separate Git check verified 64 archived proofs. These were archive checks. The Rust builds, historical changes, model turns and delivery counts were not rerun live in this review.

~~~bash
(
set -eu
cd lessons
python3 -B experiments/test_recipient.py
python3 -B experiments/audit.py
python3 -B rehearse.py
)
~~~

For the Git check, use the [source recovery guide](../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) to restore full history in a separate checkout. Point `--repo` at the restored location. The command used in the original workspace was as follows.

~~~bash
(cd lessons && python3 -B experiments/proof_archive.py --repo ../Tree-Ring-Memory)
~~~

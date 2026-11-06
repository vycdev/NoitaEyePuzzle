"""Exact committed metadata audit and stage clock for REDGATE1146."""
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/redgate_1146_20261106'
BULK = ROOT/'generated/rg1146'
START = '2026-11-06T21:14:52+00:00'
for name in ('tmp','cache'):
    (BULK/name).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(BULK/'tmp'),TMP=str(BULK/'tmp'),TEMP=str(BULK/'tmp'),
                  XDG_CACHE_HOME=str(BULK/'cache'),PYTHONDONTWRITEBYTECODE='1')
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name]='1'


def dump(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def clock(stage):
    now = datetime.now(timezone.utc)
    elapsed = (now-datetime.fromisoformat(START)).total_seconds()
    row = dict(stage=stage, utc=now.isoformat(), awake_upper_bound_seconds=elapsed,
               cap_seconds=12600, method='Conservative elapsed on owner-declared nonsleeping Mac; no power logs.')
    with (OUT/'CLOCK1146.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    if elapsed >= 12600:
        raise RuntimeError('HARD_TASK_TIME_LIMIT')
    print(json.dumps(row))
    return row


def audit():
    clock('Stage0 start')
    metadata = subprocess.check_output(['git','ls-files','results/*/RESERV*.json',
        'results/*/SOURCES*.json','results/*/FRESH*.json'], cwd=ROOT, text=True).splitlines()
    steps = {1004, *range(1006,1147)}
    paths = [p for p in metadata if any(int(x) in steps for x in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p))]
    seen_ids, covered, records = set(), set(), []
    hashes = set()
    def walk(x, key=''):
        if isinstance(x,dict):
            for k,v in x.items():
                walk(v,k.lower())
        elif isinstance(x,list):
            for v in x:
                walk(v,key)
        elif isinstance(x,int) and any(s in key for s in ('id','book','reserved','candidate')):
            if 1 <= x < 100000:
                seen_ids.add(x)
        elif isinstance(x,str):
            for m in re.findall(r'(?:PG|gutenberg\.org/(?:ebooks|cache/epub)/)(\d+)',x,re.I):
                seen_ids.add(int(m))
            if re.fullmatch('[a-f0-9]{64}',x):
                hashes.add(x)
    for p in paths:
        raw = subprocess.check_output(['git','show','HEAD:'+p],cwd=ROOT)
        walk(json.loads(raw))
        covered.update(int(v) for v in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p) if int(v) in steps)
        records.append(dict(path=p,blob=subprocess.check_output(['git','rev-parse','HEAD:'+p],cwd=ROOT,text=True).strip(),sha256=hashlib.sha256(raw).hexdigest()))
    running=[]
    for lane,folder,step in [(2,'phasedrive_1143_20261106',1143),(3,'famdiv_1145_20261106',1145)]:
        clone=ROOT.parent/('NoitaEyePuzzle-lane'+str(lane))
        path=f'results/{folder}/RESERVATIONS{step}.json'
        raw=subprocess.check_output(['git','show','HEAD:'+path],cwd=clone)
        walk(json.loads(raw));covered.add(step)
        running.append(dict(clone=str(clone),path=path,sha256=hashlib.sha256(raw).hexdigest(),read_only=True))
    candidates=[x for x in range(74200,76000) if x not in seen_ids][:128]
    dump(OUT/'RESERVATIONS1146.json',dict(step=1146,used_ids=[],reserved_ids=candidates,
         covered_steps=sorted(covered|{1146}),missing_steps=sorted(steps-covered-{1146}),
         explicit_prior_used_and_reserved_ids=sorted(seen_ids),records=records,running_lane_reservations=running,
         limitation='Only committed exact metadata; no assurance for unavailable/uncommitted reservations.',
         seeds=dict(pilot='1146100000+100*designindex+case',pilot_null='1146150000+100*designindex+case',
                    random='1146200000+case',eye_null='1146300000-3',gate='1146400000-3',gate_null='1146450000-3')))
    dump(BULK/'prior_hashes.json',sorted(hashes))
    pins=['AGENTS.md','notes/MARATHON96_20261106.md','notes/CHAINKEY_20261106.md',
          'notes/REDCOUNT_20261106.md','notes/CRIBNAME2_20261106.md']+[
          'results/marathon96_1141_20261106/'+x+'.json' for x in ('PROPOSALS1141','FREEZE1141','COUNTGATE_DESIGNS1141','KILL_TABLE1141')]+[
          'results/chainkey_1144_20261106/'+x+'.json' for x in ('CHAINS1144','FREEZE1144','COUNTGATE1144','KILL_TABLE1144')]
    dump(OUT/'PINS1146.json',[dict(path=p,sha256=sha(ROOT/p)) for p in pins])
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
    pending=ROOT/'notes/pending/step1138_IDEAS_ROWS.md'
    if pending.exists():
        if '<!-- BEGIN_STEP1138 -->' not in text:
            text+='\n<!-- BEGIN_STEP1138 -->\n'+pending.read_text()+'\n<!-- END_STEP1138 -->\n'
        pending.unlink()
    assert '<!-- BEGIN_STEP1139 -->' in text, '1139 rows missing: add from report before proceeding'
    ledger.write_text(text)
    print('metadata records',len(records),'reserved',candidates[:8], 'missing', sorted(steps-covered-{1146}))


def specification():
    from rg1146_model import NAMES,CHAIN,spec,bank,chart,ALIGN,LENGTHS
    import math
    rows=[]
    for name in NAMES+[CHAIN]:
        d=spec(name)
        rows.append(dict(**d,positions=list(range(83)),bank=list(bank(d['recipe'])),
                         body_charts=[list(chart(b)) for b in range(9)],lengths=LENGTHS,
                         align=ALIGN,mechanical_bits=d['P']*math.log2(83),naming_bits=0,
                         paid_key_count=str(83**d['P']),carry='Previous complete body last retained ciphertext glyph added AFTER chart at t>=49; first body zero.' if d['chained'] else 'none; independent body reset'))
    rows.append(dict(id='READER_EXCHANGE_K0',positions=83,source_ranks=27,
                     mechanical_bits=0,naming_bits=math.log2(6806),paid_key_count=6806,
                     bank=list(range(27)),chart='Common affine naming u=1..82,v=0..82, zero free deck bits.',
                     counting_only=True,reason='Fails E49 admission; outside the requested paid-dial solver arms.'))
    dump(OUT/'SPEC1146.json',dict(designs=rows,
        emission='chart_b((bank[rank]+key[phase]) mod83), chart identity at t<49; carry added after chart.',
        phase='t modP before49; (q,r)=divmod(t-ALIGN[b],P). modes0:r;1:(r+q)%P;2:r if q even else P-1-r;3:(r+q(q+1)/2)%P.',
        framing='Drop original c0; local t starts0; emit then update (dials read-only).',
        scope='16 Marathon designs, chained paid-dial host; RX count-only host. All-text aliases singleton.'))


if __name__ == '__main__':
    audit();specification()

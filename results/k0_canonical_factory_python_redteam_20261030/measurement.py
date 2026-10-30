"""Task-local read-only-safe SHARED detector / 172 scalar / 368-382 floors.
Never imports producer study.py or its side-effectful helpers.
"""
import importlib.util
import json
import math
import os
import subprocess
import sys
from pathlib import Path
import factory as F
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent
MARG=('F_early','F_late','log_rate_slope','R_early_over_R_flat')

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
C=load('shared_c410',F.ROOT/'results/canonical_saved_card_census_20261029/counters.py')
G=load('shared_g410',F.ROOT/'results/threshold_neighbourhood_census_20261030/graph.py')
FLOORS=dict(zip(G.NAMES,G.BASE))

def clean(x):
    if isinstance(x,float) and not math.isfinite(x):return '+Infinity' if x>0 else '-Infinity' if x<0 else None
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [clean(v) for v in x]
    return x

def detector(rows,dest,tag):
    src=dest/(tag+'_detector_input.jsonl');dst=dest/(tag+'_detector_output.jsonl')
    src.write_bytes(b''.join(F.canonical(dict(trial=q['trial'],S=q['S']))+b'\n' for q in rows))
    env=os.environ.copy();env['UV_THREADPOOL_SIZE']='1'
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'shared_detector.cjs'),str(src),str(dst)],check=True,env=env,timeout=120)
    got=[json.loads(line) for line in dst.read_bytes().splitlines()]
    assert [z['trial'] for z in got]==[q['trial'] for q in rows]
    return [z['H'] for z in got]

def score(q):
    s=C.scalar_count(q['S'],q['H'])
    s.update(G.count(q['S'],q['H'],cap=70));s.pop('closure_witnesses')
    s.update(C.lag_count(q['S']))
    for k,v in zip(MARG,C.marginals(s['counts'],s['bin_opportunities'])):s[k]=v
    hits,joint=G.reduce(s,G.BASE);s['hits']=hits;s['joint']=joint
    s['Q']=q.get('Q');s['gap']=q.get('gap');s['source_attempts']=q.get('source_attempts')
    s.update({k:q[k] for k in ['id','trial','stage','control','language']})
    return clean(s)

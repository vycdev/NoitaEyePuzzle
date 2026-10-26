"""Stronger-oracle continuation: solve only missing letter names with a frozen LM.

Input is a fully decoded abstract token stream. This deliberately grants much
more than a crib attack knows; it cannot be counted as cipher/key recovery.
"""
import argparse
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys
import time
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];GEN=ROOT/'results/near_class_crib_feasibility_20261025/generated'
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
sys.path.insert(0,str(GEN/'python-cp'))
import numpy as np

def solve(packet,table,seed=1):
    start=time.perf_counter();a=packet['a'];texts=packet['tokens'];locked=set(packet['locked']);hidden=sorted(set(range(a))-locked)
    grams=[]
    for text in texts:
        h=[a-1]*3
        for v in text:grams.append(h+[v]);h=h[1:]+[v]
    grams=np.asarray(grams,dtype=np.int32);weights=np.asarray([a**3,a*a,a,1],dtype=np.int32)
    # Initial contexts are literal SPACE, not unknown token IDs.
    # SPACE is guaranteed present in the supplied opening cribs in these cases.
    assert a-1 in locked
    def score(mapping):return float(table[(mapping[grams]*weights).sum(axis=1)].sum(dtype=np.float64))
    rng=random.Random(seed);best=None;bestscore=-math.inf;evals=0
    restarts=24;steps=2400
    if len(hidden)<=1:
        best=np.arange(a,dtype=np.int32);bestscore=score(best);evals=1
    else:
        for restart in range(restarts):
            mapping=np.arange(a,dtype=np.int32);values=hidden[:];rng.shuffle(values);mapping[hidden]=values
            current=score(mapping);evals+=1
            if current>bestscore:bestscore=current;best=mapping.copy()
            for step in range(steps):
                u,v=rng.sample(hidden,2);mapping[u],mapping[v]=mapping[v],mapping[u];value=score(mapping);evals+=1
                temperature=max(.1,8*(1-step/steps)**2)
                if value>=current or rng.random()<math.exp(max(-700,(value-current)/temperature)):
                    current=value
                    if current>bestscore+1e-9:bestscore=current;best=mapping.copy()
                else:mapping[u],mapping[v]=mapping[v],mapping[u]
    return dict(plaintext=[[int(best[v]) for v in p] for p in texts],mapping=best.tolist(),score=bestscore,score_evaluations=evals,unanchored=len(hidden),seconds=time.perf_counter()-start,method='24restarts x2400swap annealing; fixed letter identities from cribs; all remaining letters bijective; existing frozen noisy4gram model; no cipher repairs or edits.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('packet');p.add_argument('table');p.add_argument('output');p.add_argument('--seed',type=int,default=1);args=p.parse_args()
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001):raise OSError('wake')
    try:
        data=json.loads(Path(args.packet).read_bytes());table=np.fromfile(args.table,dtype='<f4');result=solve(data,table,args.seed)
        with Path(args.output).open('x',encoding='utf8') as f:json.dump(result,f,separators=(',',':'))
        print(json.dumps({k:v for k,v in result.items() if k not in ['plaintext','mapping']}),flush=True)
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)

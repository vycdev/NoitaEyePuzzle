#!/usr/bin/env python3
import copy,hashlib,json
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
from finalize import count,load
p=Path(__file__).resolve().parent;gen=p/'generated';rows=[json.loads(x)['o'] for x in (gen/'dev.jsonl').read_text().splitlines()]
pos=next(r['outputs'][0] for r in rows if r['cell']=='k0' and r['reader']=='LF4')
neg=next(pair for r in rows for pair in r['outputs'] if r['reader']=='LF4' and not count(''.join('1' if x==y else '0' for x,y in zip(*pair)))[0][0])
assert count(''.join('1' if x==y else '0' for x,y in zip(*pos)))[0][0]==1
hits=0;nullhits=0; rng=np.random.default_rng(378300000); tmp=gen/'calibration.jsonl'
for run in range(100):
  types=rng.permutation(np.repeat(np.arange(4),[700,100,300,900]));
  with tmp.open('w') as f, (gen/'calibration_null.jsonl').open('w') as nf:
   for rep,t in enumerate(types):
    wrong=t in (1,3);core=t in (2,3);o={'rep':rep,'lang':rep%2,'cell':'k2','reader':'LF4','outputs':[pos if wrong else neg,pos if core else neg],'guards':[[0,0],[0,0]]}
    raw=json.dumps(o,separators=(',',':'));f.write(json.dumps({'o':o,'hash':hashlib.sha256(raw.encode()).hexdigest()},separators=(',',':'))+'\n');o['outputs'][1]=o['outputs'][0];raw=json.dumps(o,separators=(',',':'));nf.write(json.dumps({'o':o,'hash':hashlib.sha256(raw.encode()).hexdigest()},separators=(',',':'))+'\n')
  d,_,_,_=load(tmp,2000,calibration=True);x=d[:,2,2,:,0]; b=int(((x[:,0]==1)&(x[:,1]==0)).sum()); c=int(((x[:,0]==0)&(x[:,1]==1)).sum());hits+=binomtest(b,b+c,.5).pvalue<.01
  nd,_,_,_=load(gen/'calibration_null.jsonl',2000,calibration=True);nx=nd[:,2,2,:,0];nb=int(((nx[:,0]==1)&(nx[:,1]==0)).sum());nc=int(((nx[:,0]==0)&(nx[:,1]==1)).sum());nullhits+=int((nb+nc)>0 and binomtest(nb,nb+nc,.5).pvalue<.01)
assert hits>=80 and nullhits==0
print(json.dumps({'fixed_replicates':100,'groups_each':2000,'wrong_probability':.5,'core_probability':.6,'paired_exact_alpha':.01,'detections':int(hits),'identical_arm_false_detections':nullhits,'instrument_only':True}))

import sys,json,hashlib,importlib.util
from pathlib import Path
from fractions import Fraction
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/favoured_set_eye_test_20261029')
L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/favoured_set_calibration_20261029/generated')
def digest(p):
 b=Path(p).read_bytes();return len(b),hashlib.sha256(b).hexdigest()
def verify(p):
 n,h=digest(p['path']);assert (n,h)==(p['bytes'],p['sha256']),p['path']
for name,seal in [('PROTOCOL.json','PROTOCOL_SEAL.json'),('THRESHOLD.json','THRESHOLD_SEAL.json')]:verify(json.loads((P/seal).read_text()))
protocol=json.loads((P/'PROTOCOL.json').read_text()); pre=json.loads((P/'PRECHECK.json').read_text())
for pin in protocol['pins']+pre['inputs']:verify(pin)
tau=json.loads((P/'THRESHOLD.json').read_text());assert tau['tau']==0.08167097614201096 and tau['strict']
spec=importlib.util.spec_from_file_location('statistic',P/'statistic.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
assert mod.MASK==[24,24,24,5,9,5,20,20,20] and mod.GROUPS==[[0,1,2],[3,4],[5],[6,7,8]]
def scalar(S):
 hits=Fraction(); folds=[]
 for g in mod.GROUPS:
  train=[0]*83;test=[0]*83
  for i,row in enumerate(S):
   for x in row[mod.MASK[i]:]: (test if i in g else train)[x]+=1
  b=sorted(train,reverse=True)[40];above=[i for i in range(83) if train[i]>b];tied=[i for i in range(83) if train[i]==b];w=Fraction(41-len(above),len(tied));h=sum(test[i] for i in above)+w*sum(test[i] for i in tied);hits+=h
  folds.append(dict(group=g,above=above,tied=tied,tie_weight=str(w),boundary=b,heldout_hits=str(h)))
 return dict(T=float(hits)/876-41/83,heldout_hits=str(hits),denominator=876,folds=folds)
cases=[]
for kind in ['uniform','tc']:
 with (L/f'validation_{kind}.jsonl').open() as f:
  for i in range(8):
   p=json.loads(next(f));a=scalar(p['S']);b=mod.score(p['S']);assert a==b
   assert a['T']==next(c['new_T'] for c in pre['cases'] if c['kind']==kind and c['ordinal']==i)
   renamed=scalar([[(37*x+13)%83 for x in row] for row in p['S']]);assert renamed['heldout_hits']==a['heldout_hits']
   cases.append({'kind':kind,'ordinal':i,'score':a})
assert mod.selection([0]*83)==([],list(range(83)),Fraction(41,83),0)
assert mod.selection([10]*40+[5]*3+[0]*40)==(list(range(40)),[40,41,42],Fraction(1,3),5)
out={'verdict':'PARTIAL','protocol_pins':len(protocol['pins']),'synthetic_input_pins':len(pre['inputs']),'cases':cases,'hand_ties':2,'renamings':16,'threshold':tau['tau'],'note':'Runtime source closure and source/key contracts not yet checked.'}
Path('results/favoured_source_arms_audit_20261029/PRECHECK.json').write_text(json.dumps(out,indent=2)+'\n')

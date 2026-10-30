import pathlib,time,json,collections
from confusion667 import *
from depth667 import brute,val
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl');rows=list(read(P));corners=populations(rows);saved=json.loads((G/'vectors.json').read_text())['records'];by={(r['scope'],r['arm'],r['trial']):r for r in saved};checks=[];t0=time.monotonic()
for scope in STRATA:
 for targetarm in ARMS:
  langs=('en','fi') if scope=='all' else (scope,)
  for lang in langs:
   target=min((r for (a,t),r in corners.items() if a==targetarm and r['language']==lang),key=lambda r:r['trial']);v=[val(target[f]) for f in FEATURES]
   for ref in ARMS:
    rr=[[val(x[f]) for f in FEATURES] for (a,t),x in corners.items() if a==ref and t!=target['trial'] and (scope=='all' or x['language']==scope)];a=brute(v,rr);b=by[scope,targetarm,target['trial']]['values'][ref]
    assert (a is None)==(b is None)
    if a is not None:assert a[0]==b['outside'] and a[1]==b['p'] and dict(a[2])=={i:n for i,n in enumerate(b['calibration']) if n},(scope,targetarm,ref,target['trial'],a,b)
    checks.append({'scope':scope,'target':targetarm,'reference':ref,'trial':target['trial'],'language':lang,'n_reference':len(rr)})
  print(scope,targetarm,'checks',len(checks),'seconds',round(time.monotonic()-t0,2),flush=True)
write(D/'BRUTE_AUDIT.json',{'status':'PASS','checks':checks,'cell_coverage':147,'balanced_pooled_targets_per_cell':2,'language_cells_targets_per_cell':1,'seconds':time.monotonic()-t0})

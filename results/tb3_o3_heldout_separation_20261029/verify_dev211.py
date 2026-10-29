"""Independent lag and physical checks on development packets only."""
import json,math,pathlib,collections
import split211 as S
import counters211 as C
from recount211 import FEATURES,same
B=pathlib.Path(__file__).resolve().parent;G=B/'generated'
rows={(r['cohort'],r['trial']):r for l in (G/'dev_features.jsonl').open() if (r:=json.loads(l))}
scores={}
p='/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_scores.jsonl'
for line in open(p):
 q=json.loads(line);key=('O3',q['trial'])
 if q['id']=='O3' and key in rows:scores[key]=q
assert len(scores)==128
fail=[];n=0;maxerr=0.
for key,q in scores.items():
 r=rows[key]['values']
 for i,name in enumerate(FEATURES):
  if name not in q:continue
  n+=1
  if not same(r[i],q[name]):fail.append([key,name,r[i],q[name]])
  elif r[i] is not None and math.isfinite(r[i]) and math.isfinite(q[name]):maxerr=max(maxerr,abs(r[i]-q[name]))
checked=collections.Counter();lags=0;physical=0;characters=0
for cohort,path,arm in S.FILES:
 for line in path.open():
  q=json.loads(line);key=(cohort,q['trial'])
  if q['id']!=arm or key not in rows:continue
  v=rows[key]['values']; alt=C.independent_returns(q['S'])
  for k,x in enumerate(alt['marginals']):
   if not same(v[9+k],x):fail.append([key,'independent_marginal',k,v[9+k],x])
  lags+=1
  if checked[cohort]<16:
   # Independent direct card array simulation in each direction, with reset per message.
   key_=q['key']; deck0=key_['deck'];read=key_['read'];actions=key_['actions']
   for pt,ct in zip(q['pt'],q['S']):
    deck=deck0[:];out=[]
    for a in pt:
     out.append(deck[read[a]]);deck=[deck[i] for i in actions[a]]
    if out!=ct:fail.append([key,'reencode'])
    deck=deck0[:];out=[]
    for symbol in ct:
     site=deck.index(symbol)
     if site not in read:fail.append([key,'not_a_read']);break
     a=read.index(site);out.append(a);deck=[deck[i] for i in actions[a]]
    if out!=pt:fail.append([key,'decode'])
    characters+=len(ct)
   physical+=1;checked[cohort]+=1
result={'status':'PASS' if not fail else 'DISCREPANCY','O3_saved_fields_compared':n,'O3_packets':len(scores),'O3_max_abs_error':maxerr,'independent_marginal_packets':lags,'physical_roundtrip_packets':physical,'physical_packets_by_cohort':dict(checked),'characters':characters,'failures':fail}
(B/'DEV_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
assert not fail

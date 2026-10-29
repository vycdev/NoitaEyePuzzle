import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import json,hashlib,itertools,time,datetime,sys,collections, pathlib
import numpy as np
from scipy.stats import beta
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029'); V=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029'); B=[(0,4),(4,8),(8,16),(16,32),(32,64)]
def clock(stage,**kw):
 t=datetime.datetime.now(datetime.timezone.utc); elapsed=(t-datetime.datetime.fromisoformat('2026-10-29T19:12:49+00:00')).total_seconds(); assert elapsed<10800
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=t.isoformat(),elapsed=elapsed,**kw))+'\n')
def dump(path,obj):path.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(path):
 b=path.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def bins(c):return [sum(c[a:b]) for a,b in B]
def decision(c,o):
 e,m,t=c[0],sum(c[1:4]),c[4]; E,M,T=o[0],sum(o[1:4]),o[4]
 rates=[e/E if E else None,m/M if M else None,t/T if T else None]
 return rates, None if not E or not M or not T else e*M<m*E and t*E<e*T and t*M<m*T
def direct(S):
 c=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  if d==0 or d==n:continue
  for k in range(1,min(64,n-d-1)+1):o[k-1]+=1;c[k-1]+=a[d+k]==b[d+k]
 return c,o
def stream(S):
 c=[0]*64;o=[0]*64
 for j in range(len(S)):
  for i in range(j):
   d=next((x for x,(u,v) in enumerate(zip(S[i],S[j])) if u!=v),None)
   if d is None or d==0:continue
   for pos in range(d+1,min(d+65,len(S[i]),len(S[j]))):
    idx=pos-d-1;o[idx]+=1;c[idx]+=int(S[i][pos]==S[j][pos])
 return c,o
def ci(k,n,alpha=.05):return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.] if n else [None,None]
def tables(rows):
 result=[]
 for cohort in sorted(set(x['cohort'] for x in rows)):
  for lang in ['all','en','fi']:
   sub=[x for x in rows if x['cohort']==cohort and (lang=='all' or x['language']==lang)];good=[x for x in sub if x['hump'] is not None]; k=sum(x['hump'] for x in good);result.append(dict(cohort=cohort,language=lang,n=len(sub),valid=len(good),missing=len(sub)-len(good),humped=k,interval95=ci(k,len(good))))
 return result
def checkrows(rows,expected):
 ids=[x['uid'] for x in rows]; assert len(ids)==len(set(ids)) and set(ids)==set(expected)
 for x in rows:
  assert bins(x['lag_counts'])==x['counts'] and bins(x['lag_opportunities'])==x['opportunities']; assert decision(x['counts'],x['opportunities'])==(x['rates'],x['hump'])
def close(path,rows):
 with path.open('w') as f:
  for x in rows:f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
 return sha(path)
def fixtures():
 n=0
 for a in range(7):
  for b in range(7):
   for aa in itertools.product(range(2),repeat=a):
    for bb in itertools.product(range(2),repeat=b):assert direct([aa,bb])==stream([aa,bb]);n+=1
 # Single pair witnesses, every bin boundary and clipping.
 for k in [1,4,5,8,9,16,17,32,33,64]:
  a=[0]*67;b=[0,1]+[1]*65;b[1+k]=0;c,o=direct([a,b]);assert c[k-1]==1 and o[k-1]==1
 o=[144,144,288,576,1152]; assert decision([3,12,23,46,5],o)[1] is True;assert decision([12,12,24,48,96],o)[1] is False; assert decision([0]*5,o)[1] is False;assert decision([0]*5,[0,1,1,1,1])[1] is None
 # Concrete pair strings witnesses for strong, flat and monotone count profiles.
 witnesses=[]
 for spec in ([1,5,9,17],[1,5,9,17,33],[1,2,3,4,5,9]):
  a=[0]*67;b=[0,1]+[1]*65
  for k in spec:b[1+k]=0
  c,op=direct([a,b]);assert (c,op)==stream([a,b]);witnesses.append(dict(equal_lags=list(spec),counts=bins(c),opportunities=bins(op)))
 # Actual row writer and finalizer; detect corrupt counts with valid rewritten footer, missing, duplicate.
 c,o=direct([[0]*67,[0,1]+[1]*65]);bc,bo=bins(c),bins(o);rate,h=decision(bc,bo);x=dict(uid='fixture',cohort='fixture',language='en',lag_counts=c,lag_opportunities=o,counts=bc,opportunities=bo,rates=rate,hump=h);p=G/'fixture_rows.jsonl';foot=close(p,[x]);assert foot==sha(p); checkrows([x],['fixture']); failures=[]
 for typ in ['count','predicate','missing','duplicate']:
  y=json.loads(json.dumps(x)); rr=[y]
  if typ=='count':y['counts'][0]+=1
  if typ=='predicate':y['hump']=not y['hump']
  if typ=='missing':rr=[]
  if typ=='duplicate':rr=[y,y]
  close(p,rr)
  try:checkrows(rr,['fixture'])
  except AssertionError:failures.append(typ)
 assert len(failures)==4;assert len(tables([x]))==3
 return dict(exhaustive_pairs=n,boundaries=True,clipping=True,witnesses=witnesses,corruptions_detected=failures)
def capability():
 rng=np.random.default_rng(263000000);O=np.array([144,144,288,576,1152]);result={}
 for n in [128,256]:
  a=rng.binomial(O,[.02,.08,.08,.08,.005],size=(2048,n,5));b=rng.binomial(O,.04,size=(2048,n,5))
  def hump(x):
   e=x[:,:,0];m=x[:,:,1:4].sum(axis=2);t=x[:,:,4];return (e*1008<m*144)&(t*144<e*1152)&(t*1008<m*1152)
  aa=hump(a).mean(axis=1);bb=hump(b).mean(axis=1);delta=aa-bb;success=int((delta>=.50).sum());lower=float(beta.ppf(.05,success,2048-success+1)) if success else 0.;result[str(n)]=dict(success=success,replicates=2048,lower_one_sided_95=lower,mean_plant=float(aa.mean()),mean_flat=float(bb.mean()),min_separation=float(delta.min()),mean_separation=float(delta.mean()),pass_=success/2048>=.8 and lower>=.8)
 return result
def load():
 inv=json.loads((ROOT/'COHORT_INVENTORY.json').read_text());coh={x['cohort']:x for x in inv};pins=json.loads((P/'SELECTION_PINS.json').read_text());rows=[]
 for pin in pins:
  path=pathlib.Path(pin['path'])
  if not str(path).endswith('_packets.jsonl'):continue
  assert sha(path)==dict(bytes=pin['bytes'],sha256=pin['sha256'])
  v2='main_v2_packets' in str(path);source=path.parent.parent.name.replace('_20261029','');phase=path.name.split('_')[0];stage='fresh' if phase=='main' else phase
  for line in path.open():
   q=json.loads(line)
   if v2:
    if q['id']!='TB3':continue
    key='234|main_v2|TB3|none'
   else:
    key='|'.join([source,stage,q['id'],'none' if q.get('control') is None else 'shuffle' if q['control'] else 'original'])
    if key not in coh:continue
    assert q['trial'] in coh[key]['trials']
   uid=key+'|'+str(q['trial']);rows.append((uid,key,q))
 rows.sort(key=lambda x:x[0]);assert len(rows)==3456 and len(set(x[0] for x in rows))==3456
 for k,x in coh.items():assert set(q['trial'] for _,kk,q in rows if kk==k)==set(x['trials'])
 assert sum(k=='234|main_v2|TB3|none' for _,k,q in rows)==256
 return rows
def score(uid,k,q,fn=direct):
 c,o=fn(q['S']);bc,bo=bins(c),bins(o);rates,h=decision(bc,bo)
 return dict(uid=uid,cohort=k,language=q['language'],trial=q['trial'],book=q['book'],key_hash=q.get('key_hash'),source_hash=q.get('source_hash'),baseline_source_hash=q.get('baseline_source_hash'),source_trial=q.get('source_trial'),key_trial=q.get('key_trial'),lag_counts=c,lag_opportunities=o,counts=bc,opportunities=bo,rates=rates,hump=h)
def main():
 clock('before preparation');fix=fixtures();cap=capability();dump(P/'PREPARATION.json',dict(fixtures=fix,capability=cap));assert all(x['pass_'] for x in cap.values());clock('preparation checkpoint')
 # Freeze all implementation, definition and source selection before any packet pilot/census.
 dump(P/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:sha(p) for p in [P/'PROTOCOL.md',P/'SELECTION_PINS.json',P/'census263.py']},capability=cap))
 clock('before pilot');allrows=load();chosen=[]
 for k in sorted(set(x[1] for x in allrows)):
  rr=[x for x in allrows if x[1]==k]
  if k.startswith('234|'):chosen.extend(rr[:8])
  else:
   for l in ['en','fi']:chosen.append(next(x for x in rr if x[2]['language']==l))
 t=time.monotonic();pilot=[score(*x) for x in chosen];assert all(score(*x,fn=stream)==z for x,z in zip(chosen,pilot));checkrows(pilot,[x[0] for x in chosen]);elapsed=time.monotonic()-t;projection=elapsed*3456/len(chosen)*4+600;dump(P/'PILOT.json',dict(records=len(chosen),seconds=elapsed,conservative_projection_seconds=projection,independent_agreement=True));assert projection<10000;clock('pilot checkpoint')
 clock('before census');out=[score(*x) for x in allrows];checkrows(out,[x[0] for x in allrows]);seal=close(G/'ROWS.jsonl',out);table=tables(out);dump(P/'TABLES.json',table);dump(P/'CLOSED_SEAL.json',dict(rows=seal,tables=sha(P/'TABLES.json'),n=len(out),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));clock('census checkpoint')
 clock('before validation'); errors=[]
 for x,z in zip(allrows,out):
  zz=score(*x,fn=stream)
  if z!=zz:errors.append(z['uid'])
 assert not errors; checkrows(out,[x[0] for x in allrows]);assert tables(out)==table
 dump(P/'VALIDATION.json',dict(recounted=len(out),differences=errors,interval_tables_rebuilt=len(table),footer=sha(G/'ROWS.jsonl')==seal));clock('validation checkpoint')
if __name__=='__main__':main()

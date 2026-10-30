#!/Users/vycdev/eyeloop/venv/bin/python
"""Saved 644 lag-parity study; run controls, pilot, census, validate in order."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[n]='1'
import collections, datetime, hashlib, itertools, json, math, pathlib, subprocess, sys, time
import numpy as np
from controls713 import literal,events
from physical713 import verify
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030'); ROLES=('K0','R_6_3','R_6_3_NULL'); SEED=71320261030

def clock(stage, reserve=True):
 now=datetime.datetime.now(datetime.timezone.utc); end=datetime.datetime.fromisoformat('2026-10-30T15:55:10+00:00'); left=(end-now).total_seconds(); p={'stage':stage,'utc':now.isoformat(),'remaining_s':left};
 with (D/'CLOCK_713.jsonl').open('a') as f:f.write(json.dumps(p)+'\n')
 if left < (1200 if reserve else 0): raise TimeoutError(stage)
 return left

def save(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def readlines(p):
 with p.open() as f:
  for line in f: yield json.loads(line)
def sig(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def ratio(a,b):return a/b if b else None

def count(S, fn):
 pairs=[]
 for i,j in itertools.combinations(range(9),2):
  f,h,o,e,r=fn(S[i],S[j]);pairs.append([i,j,f,h,o,e,r])
 return pairs

def row(p,r):
 a=count(p['S'],literal); b=count(p['S'],events)
 assert a==b,(p['trial'],p['id'],'reducers')
 z=np.array([[x[q] for x in a] for q in (3,4,5,6)],dtype=np.int64).sum(axis=1).tolist()
 for name,v in zip(('lag_counts','opportunities','first_counts','risk_counts'),z):assert v==r[name],(p['trial'],p['id'],name)
 s=sum(z[0][:32]);assert s==r['S2'] and (ratio(sum(z[0][:8]),s)==r['E8']), (p['trial'],p['id'],'S2/E8')
 return {'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'corner':r['group_corner'],'arrays':z,'pairs':[[x[0],x[1],x[2],sum(x[3][::2]),sum(x[4][::2]),sum(x[3][1::2]),sum(x[4][1::2])] for x in a]}

def aggregate(rows):
 # Each cell is calculated from group contributions, after filtering, not before.
 cells={}
 for lang in ('all','en','fi'):
  for role in ROLES:
   for subset in ('all','own_corner','joint_corner'):
    joint={r['trial'] for r in rows if r['id']=='K0' and r['corner']} & {r['trial'] for r in rows if r['id']=='R_6_3' and r['corner']}
    v=[r for r in rows if r['id']==role and (lang=='all' or r['language']==lang) and (subset=='all' or (r['corner'] if subset=='own_corner' else r['trial'] in joint))]
    arr=np.array([r['arrays'] for r in v],dtype=np.int64) if v else np.zeros((0,4,64),dtype=np.int64)
    total=arr.sum(axis=0); bins=[]
    for lo,hi in ((1,8),(9,16),(17,32),(33,64),(1,64)):
     odd=np.arange(lo-1,hi,2); even=np.arange(lo,hi,2)
     oh=int(total[0,odd].sum());oo=int(total[1,odd].sum());eh=int(total[0,even].sum());eo=int(total[1,even].sum());orr=ratio(oh,oo);er=ratio(eh,eo)
     bins.append({'lag':[lo,hi],'odd_hits':oh,'odd_opportunities':oo,'even_hits':eh,'even_opportunities':eo,'odd_rate':orr,'even_rate':er,'D':er-orr if er is not None and orr is not None else None})
    pairs=[]
    for q in range(36):
     p=[r['pairs'][q] for r in v]; h=sum(x[3] for x in p); o=sum(x[4] for x in p); hh=sum(x[5] for x in p); oo=sum(x[6] for x in p)
     pairs.append({'pair':list(list(itertools.combinations(range(9),2))[q]),'odd_hits':h,'odd_opportunities':o,'even_hits':hh,'even_opportunities':oo})
    cells[f'{lang}/{role}/{subset}']={'n':len(v),'bins':bins,'hits':total[0].tolist(),'opportunities':total[1].tolist(),'first':total[2].tolist(),'risk':total[3].tolist(),'pairs':pairs}
 return cells

def groupD(r):
 h,o=r['arrays'][:2]; od=ratio(sum(h[::2]),sum(o[::2])); ev=ratio(sum(h[1::2]),sum(o[1::2]));return None if od is None or ev is None else ev-od

def bootstrap(rows,draws=2000):
 # Counts are whole block weights; strata retain their observed sizes.
 ids=sorted({r['trial'] for r in rows}); by={(r['trial'],r['id']):r for r in rows}; strata=collections.defaultdict(list)
 for i,t in enumerate(ids):
  r=by[t,'K0'];strata[(r['language'],r['book'])].append(i)
 rng=np.random.default_rng(SEED); values=[]
 ds=np.array([[groupD(by[t,role]) if groupD(by[t,role]) is not None else np.nan for role in ROLES] for t in ids]); dif=ds[:,1]-ds[:,0]
 for _ in range(draws):
  ix=np.concatenate([rng.choice(v,len(v),replace=True) for _,v in sorted(strata.items())]);x=dif[ix]; values.append(None if np.isnan(x).all() else float(np.nanmean(x)))
 good=sorted(x for x in values if x is not None); interval=[good[math.ceil(.025*len(good))-1],good[math.ceil(.975*len(good))-1]] if good else None
 return {'seed':SEED,'draws':values,'undefined':len(values)-len(good),'primary':float(np.nanmean(dif)) if np.isfinite(dif).any() else None,'interval':interval}

def markdown(c,b):
 lines=['|Scope|Role|Subset|Bin|Odd hits/opportunities|Even hits/opportunities|D|','|---|---|---|---|---:|---:|---:|']
 for key,v in sorted(c.items()):
  for a in v['bins']:
   lines.append('|'+key.replace('/','|')+'|%d–%d|%d/%d|%d/%d|%s|' % (*a['lag'],a['odd_hits'],a['odd_opportunities'],a['even_hits'],a['even_opportunities'],a['D']))
 lines += ['',f"Paired group-mean contrast: {b['primary']}; nearest-rank 95% interval: {b['interval']}; undefined draws: {b['undefined']}."]
 return '\n'.join(lines)+'\n'

def null_check(p,parent):
 perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(a,b) in enumerate(zip(p['S'],parent['S'])):
  assert collections.Counter(a)==collections.Counter(b)
  end=max(next((n for n in range(min(len(b),len(c))) if b[n]!=c[n]),min(len(b),len(c))) for j,c in enumerate(parent['S']) if i!=j)
  assert a[:end+1]==b[:end+1] and all(x!=y for x,y in zip(a,a[1:]))
 for h in parent['H']:
  for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):assert p['S'][body][t]==perm[parent['S'][body][t]]

def blocks(ids=None,physical=False):
 hist={(r['trial'],r['id']):r for r in readlines(SRC/'generated/main/rows.jsonl') if r['id'] in ROLES and (ids is None or r['trial'] in ids)}
 current={}; results=[]; physical_count=0; null_count=0; chars=0; compute=0.0
 for p in readlines(SRC/'generated/main/packets.jsonl'):
  if p['id'] not in ROLES or (ids is not None and p['trial'] not in ids):continue
  tick=time.monotonic()
  assert sig(p['pt'])==p['source_hash'] and sig(p['key'])==p['key_hash'] if p['id']!='R_6_3_NULL' else True
  if p['id']=='R_6_3':current[p['trial']]=p
  if physical:
   if p['id']=='R_6_3_NULL':null_check(p,current[p['trial']]);null_count+=1
   else:chars+=verify(p); physical_count+=1
  results.append(row(p,hist[p['trial'],p['id']]));compute+=time.monotonic()-tick
 assert len(results)==len(hist)
 return results,{'physical_originals':physical_count,'physical_characters':chars,'nulls':null_count,'compute_seconds':compute}

def select_pilot():
 # predetermined ascending trial, eight per language, covering all book strata
 rows=[r for r in readlines(SRC/'generated/main/rows.jsonl') if r['id']=='K0']
 out=[]
 for lang in ('en','fi'):
  by=collections.defaultdict(list)
  for r in sorted(rows,key=lambda x:x['trial']):
   if r['language']==lang:by[r['book']['id']].append(r['trial'])
  for vals in by.values():out.append(vals.pop(0))
  for t in sorted(x for vals in by.values() for x in vals):
   if sum(1 for y in out if any(z['trial']==y and z['language']==lang for z in rows))>=8:break
   out.append(t)
 assert len(set(out))==16
 return set(out)

def pilot():
 left=clock('pilot_before'); t=time.monotonic(); ids=select_pilot();rows,physical=blocks(ids,True); c=aggregate(rows); b=bootstrap(rows); text=markdown(c,b); elapsed=time.monotonic()-t
 result={'ids':sorted(ids),'rows':len(rows),'physical':physical,'seconds':elapsed,'projected_full_twice_s':elapsed*256*2,'remaining_s':left,'release':False,'why':'Full report-consumer fault controls and independent serialized renderer/bootstrap reconstruction remain unimplemented; pilot does not time seed replay or independent rendering.'}
 save(D/'PILOT_PARTIAL.json',result); clock('pilot_checkpoint');print(json.dumps(result),flush=True)

if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()

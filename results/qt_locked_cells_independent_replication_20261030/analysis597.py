import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,pathlib,statistics,hashlib,sys
import numpy as np
from inverse597 import codec
from counters597 import returns,structure,EDGES
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
CELLS=['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'];FLOORS=['passages','extras','closures','noncommuting','triangle_agreements','max_offsets']
def read(p):return [json.loads(x) for x in p.open() if x.strip()]
def save(p,o):p.write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n')
def score(q):
 a=returns(q['S']);a.update(structure(q['S'],q['H']))
 for f in ('id','trial','language','book'):a[f]=q[f]
 a['occ']=[sum(a['lag_counts'][x:y])/sum(a['opportunities'][x:y]) for x,y in EDGES]
 a['late']=sum(a['lag_counts'][8:])/sum(a['opportunities'][8:]);return a
def score_packets(p):
 qs=read(p);groups={};out=[]
 for q in qs:
  groups.setdefault(q['trial'],{})[q['id']]=q
  for x,y in zip(q['pt'],q['S']):
   assert codec(q['key'],x)[0]==y and codec(q['key'],y,True)[0]==x
  out.append(score(q))
 for t,g in groups.items():
  assert set(g)==set(CELLS)
  a=g['QT_K0_2']['key'];b=g['QT_TC6_2']['key'];c=g['K0']['key']
  assert all(a[x]==b[x]==c[x] for x in ('deck','read','S','core_pairs'))
  assert all(y==x[:6] for x,y in zip(a['tapes'],b['tapes']))
  assert all(q['source_hash']==g['K0']['source_hash'] for q in g.values())
 return out
def quant(a):return [float(x) for x in np.quantile(a,[.025,.5,.975])]
def summary(rows):
 out={}
 for cell in CELLS:
  for lang in ('en','fi'):
   v=[x for x in rows if x['id']==cell and x['language']==lang]
   if not v:continue
   lag=[sum(r['lag_counts'][i] for r in v) for i in range(64)];opp=[sum(r['opportunities'][i] for r in v) for i in range(64)]
   hits={f:sum(r['hits'][f] for r in v) for f in FLOORS}
   out[cell+'_'+lang]=dict(n=len(v),S2_band=quant([x['S2'] for x in v]),E8_band=quant([x['E8'] for x in v if x['E8'] is not None]) if any(x['E8'] is not None for x in v) else None,E8_undefined=sum(x['E8'] is None for x in v),pooled_S2=sum(lag[:32]),pooled_E8_numerator=sum(lag[:8]),pooled_E8_denominator=sum(lag[:32]),occupancy=[{'hits':sum(lag[a:b]),'opportunities':sum(opp[a:b]),'rate':sum(lag[a:b])/sum(opp[a:b])} for a,b in EDGES],five_joint=sum(x['five_joint'] for x in v),six_joint=sum(x['six_joint'] for x in v),floor_hits=hits,binding=[f for f in FLOORS[:-1] if hits[f]==min(hits[j] for j in FLOORS[:-1])])
 return out
def comparisons(rows):
 if not rows:return {}
 by={(x['trial'],x['id']):x for x in rows};trials=sorted(t for t,c in by if c=='K0');rng=np.random.default_rng(597400000);out={}
 for name,a,b,field in [('early_'+c,c,'K0','occ') for c in CELLS[2:]]+[('late_stronger','QT_K0_2','QT_TC6_2','late')]:
  diffs=np.array([(by[t,a]['occ'][0]-by[t,b]['occ'][0]) if field=='occ' else by[t,a]['late']-by[t,b]['late'] for t in trials]);means=diffs[rng.integers(0,len(diffs),(10000,len(diffs)))].mean(axis=1)
  out[name]={'n':len(trials),'mean':float(diffs.mean()),'interval95':[float(x) for x in np.quantile(means,[.025,.975])],'expected':'negative'}
 return out
def writers(rows,dest):
 dest.mkdir(exist_ok=True,parents=True);save(dest/'summary.json',summary(rows));save(dest/'comparisons.json',comparisons(rows));save(dest/'failure.json',{'status':'NO_FAILURE' if rows else 'EMPTY_INPUT','rows':len(rows)})
def plant():
 # Whole-packet equality plants: repeated full nine-body structures, independently
 # shuffled labels preserve the exact predeclared early/late events.
 rng=np.random.default_rng(597000987);early=[];late=[]
 for i in range(64):
  lengths=[98,102,117,101,136,123,118,119,113]
  base=[[j+1]+[20+((t+j)%2) for t in range(1,n)] for j,n in enumerate(lengths)]
  base[0][0]=base[1][0]=0
  base[1][1:]=[22+(t%2) for t in range(1,lengths[1])]
  for lag in range(1,9):base[1][1+lag]=base[0][1+lag]
  other=[x[:] for x in base]
  for lag in range(1,9):other[1][1+lag]=22+((1+lag)%2)
  for lag in range(17,25):other[1][1+lag]=other[0][1+lag]
  perm=rng.permutation(83).tolist();base=[[perm[x] for x in b] for b in base];other=[[perm[x] for x in b] for b in other]
  assert sum(map(len,base))==1027 and all(a!=b for body in base+other for a,b in zip(body,body[1:]))
  early.append(sum(returns(base)['lag_counts'][:8]));late.append(sum(returns(other)['lag_counts'][:8]))
 diff=np.array(early)-np.array(late);detections=0
 for _ in range(1000):
  d=diff[rng.integers(0,64,64)];n=np.count_nonzero(d);p=2.0**(1-int(n)) if n else 1.;detections+=p<=.05
 return {'n_packets_per_arm':64,'samples':1000,'detected':detections,'sensitivity':detections/1000,'expected_shift':8,'alpha':.05,'method':'two-sided exact sign-flip on matched whole-packet differences'}
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='rehearse':
  writers([],G/'empty_rebuild');assert json.loads((G/'empty_rebuild/failure.json').read_text())['status']=='EMPTY_INPUT';z=plant();save(D/'SENSITIVITY.json',z);assert z['sensitivity']>=.8;print(z)
 else:
  rows=score_packets(G/mode/'packets.jsonl');save(G/mode/'scores.json',rows);writers(rows,G/mode/'tables');save(D/(mode.upper()+'_SUMMARY.json'),summary(rows));save(D/(mode.upper()+'_COMPARISONS.json'),comparisons(rows));print(mode,len(rows))

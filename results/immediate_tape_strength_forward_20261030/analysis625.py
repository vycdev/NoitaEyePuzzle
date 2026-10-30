import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,pathlib,sys
import numpy as np
from scipy import stats
from reducers625 import lag,structure,EDGES
from inverse625 import codec
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';CELLS=['TC4','TC6','core8'];FLOORS=['passages','extras','closures','noncommuting','triangle_agreements','max_offsets']
def read(p):return [json.loads(x) for x in p.open() if x.strip()]
def save(p,o):p.write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n')
def score(q):
 r=lag(q['S']);r.update(structure(q['S'],q['H']));r.update({k:q[k] for k in ('id','trial','language','book','guards','selected_guards')});r['occ']=[sum(r['lag_counts'][a:b])/sum(r['opportunities'][a:b]) for a,b in EDGES];r['late']=sum(r['lag_counts'][8:])/sum(r['opportunities'][8:]);r['corner_current']=r['five_joint'] and 45<=r['S2']<=95 and r['occ'][0]<=6/144 and r['occ'][1]>=8/144;r['corner']=r['six_joint'] and 45<=r['S2']<=95 and r['occ'][0]<=6/144 and r['occ'][1]>=8/144;return r
def score_packets(p):
 qs=read(p);groups={};out=[]
 for q in qs:
  groups.setdefault(q['trial'],{})[q['id']]=q
  for x,y in zip(q['pt'],q['S']):
   assert codec(q['key'],x)[0]==y and codec(q['key'],y,True)[0]==x
   assert all(a!=b for a,b in zip(y,y[1:]))
  out.append(score(q))
 for g in groups.values():
  assert set(g)==set(CELLS);a,b,c=(g[x]['key'] for x in CELLS)
  assert all(a[x]==b[x]==c[x] for x in ('deck','read','S','core_pairs','spare'))
  assert all(x==z[:4] and y==z[:6] for x,y,z in zip(a['tapes'],b['tapes'],c['tapes']))
  assert len({q['source_hash'] for q in g.values()})==1
 return out
def summary(rows):
 out={}
 for cell in CELLS:
  for lang in ('en','fi','pooled'):
   v=[x for x in rows if x['id']==cell and (lang=='pooled' or x['language']==lang)]
   if not v:continue
   h=[sum(r['lag_counts'][i] for r in v) for i in range(64)];o=[sum(r['opportunities'][i] for r in v) for i in range(64)];f={k:sum(r['hits'][k] for r in v) for k in FLOORS}
   out[cell+'_'+lang]={'n':len(v),'S2_median':float(np.median([r['S2'] for r in v])),'E8_pooled':sum(h[:8])/sum(h[:32]) if sum(h[:32]) else None,'S2_pooled':sum(h[:32]),'E8_undefined':sum(r['E8'] is None for r in v),'occupancy':[{'hits':sum(h[a:b]),'opportunities':sum(o[a:b]),'rate':sum(h[a:b])/sum(o[a:b])} for a,b in EDGES], 'late':sum(h[8:])/sum(o[8:]),'floor_hits':f,'five_joint':sum(r['five_joint'] for r in v),'six_joint':sum(r['six_joint'] for r in v),'corner_historical_six':sum(r['corner'] for r in v),'corner_current_five':sum(r['corner_current'] for r in v),'binding':[k for k in FLOORS[:-1] if f[k]==min(f[j] for j in FLOORS[:-1])], 'guards':sum(r['guards'] for r in v),'selected_guards':sum(r['selected_guards'] for r in v)}
 return out
def test(d):
 d=np.array(d);n=len(d);mean=float(d.mean());
 if n<2:return {'n':n,'mean':mean,'interval95':None,'p_two_sided':None}
 se=float(stats.sem(d));crit=float(stats.t.ppf(.975,n-1));p=float(2*stats.t.sf(abs(mean/se),n-1)) if se else (0. if mean else 1.);return {'n':n,'mean':mean,'interval95':[mean-crit*se,mean+crit*se],'p_two_sided':p}
def comparisons(rows):
 if not rows:return {}
 by={(r['trial'],r['id']):r for r in rows};ts=sorted(t for t,c in by if c=='core8');out={}
 for a,b in [('core8','TC4'),('core8','TC6'),('TC6','TC4')]:
  for field in ['late','early']:
   d=[(by[t,a]['late']-by[t,b]['late']) if field=='late' else (by[t,a]['occ'][0]-by[t,b]['occ'][0]) for t in ts];out[a+'_minus_'+b+'_'+field]=test(d)

 for a,b in [('core8','TC4'),('core8','TC6'),('TC6','TC4')]:
  for k in FLOORS+['five_joint','six_joint','corner_current','corner']:
   def f(r): return r['hits'][k] if k in FLOORS else r[k]
   out[a+'_minus_'+b+'_'+k]=test([int(f(by[t,a]))-int(f(by[t,b])) for t in ts])
 return out
def writers(rows,dest):
 dest.mkdir(parents=True,exist_ok=True);save(dest/'summary.json',summary(rows));save(dest/'comparisons.json',comparisons(rows));save(dest/'failure.json',{'status':'NO_FAILURE' if rows else 'EMPTY_INPUT','rows':len(rows)})
if __name__=='__main__':
 mode=sys.argv[1];rows=score_packets(G/mode/'packets.jsonl');save(G/mode/'scores.json',rows);writers(rows,G/mode/'tables');save(D/(mode.upper()+'_SUMMARY.json'),summary(rows));save(D/(mode.upper()+'_COMPARISONS.json'),comparisons(rows));print(mode,len(rows))

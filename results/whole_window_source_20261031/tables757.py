import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from run757 import *
import numpy as np

def bootstrap(rows,dest):
 idx=collections.defaultdict(dict)
 for r in rows:idx[r['trial']][r['id']]=r
 ts=sorted(idx);at={t:i for i,t in enumerate(ts)};strata=collections.defaultdict(list)
 for t in ts:
  v=idx[t];r=next(iter(v.values()));strata[(r['language'],r['book'],tuple(sorted(v)))].append(t)
 rng=np.random.default_rng(757090000);plan=np.concatenate([rng.choice([at[t] for t in pool],(2000,len(pool)),replace=True) for key,pool in sorted(strata.items())],axis=1);fields=['S2','E8','R','J','M','rigid_run_count','longest_run','joint','C5','CM',*FLOORS,*['bin'+str(j) for j in range(5)]];arms=list(dict.fromkeys(r['id'] for r in rows));keys=[a+'/'+f for a in arms for f in fields];draws=np.empty((2000,len(keys)));columns={}
 for j,key in enumerate(keys):
  a,f=key.split('/');v=[]
  for t in ts:
   r=idx[t].get(a)
   x=None if r is None else sum(r['lag'][BINS[int(f[3:])][0]:BINS[int(f[3:])][1]]) if f.startswith('bin') else r[f]
   v.append(np.nan if x is None else x)
  vals=np.array(v)[plan];event=f in ('joint','C5','CM');d=np.nanmean(vals,axis=1) if event else np.nanmedian(vals,axis=1);draws[:,j]=d;columns[key]=dict(lower95=float(np.nanquantile(d,.025)),upper95=float(np.nanquantile(d,.975))) if np.isfinite(d).any() else None
 dest.mkdir(exist_ok=True);np.save(dest/'draws.npy',draws);np.save(dest/'plan.npy',plan);z=dict(seed=757090000,draws=2000,unit='whole paired block; language/book/exact arm and null allocation strata',columns=columns);save('bootstrap.json',z,dest);return z

def main():
 clock('all_table_rebuild_before',delivery=True);receipts=[]
 for stage in ('instrument','frontier','pilot','main'):
  d=G/stage
  if not (d/'rows.jsonl').exists():continue
  rows=list(stream(d/'rows.jsonl'));normal=G/(stage+'_tables');empty=G/(stage+'_empty_rebuild');normal.mkdir(exist_ok=False);empty.mkdir(exist_ok=False)
  arms=list(dict.fromkeys(r['id'] for r in rows));cells=[a for a in arms if not a.startswith('BASELINE__') and not a.endswith('_NULL')]
  def build(rr):
   if stage=='frontier':return frontier(rr,cells)
   if stage in ('pilot','main'):return finalizer(rr,cells)
   return dict(groups={a+'/'+lang:group([r for r in rr if r['id']==a and (lang=='all' or r['language']==lang)]) for a in arms for lang in ('all','en','fi')})
  z=build(rows);save('tables.json',z,normal);b=bootstrap(rows,normal);reloaded=json.loads(canon(rows));zz=build(reloaded);save('tables.json',zz,empty);bb=bootstrap(reloaded,empty);assert canon(z)==canon(zz) and canon(b)==canon(bb);assert np.array_equal(np.load(normal/'draws.npy'),np.load(empty/'draws.npy'),equal_nan=True);assert np.array_equal(np.load(normal/'plan.npy'),np.load(empty/'plan.npy'))
  # FINAL_TABLES and FRONTIER numerical consumers are also compared to production outputs.
  if stage=='frontier':assert canon(z)==canon(load(P/'FRONTIER.json'))
  if stage=='main':assert canon(z)==canon(load(P/'FINAL_TABLES.json'))
  save(stage.upper()+'_BOOTSTRAP.json',b);receipts.append(dict(stage=stage,rows=len(rows),canonical_tables=True,all2000_resamples_equal=True,draw_plan_equal=True))
 save('EMPTY_REBUILD.json',dict(status='PASS',stages=receipts));clock('all_table_rebuild_checkpoint',delivery=True)
if __name__=='__main__':main()

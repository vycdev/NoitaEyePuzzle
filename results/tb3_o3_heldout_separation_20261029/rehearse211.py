"""Run actual analysis and export branches on fixtures and development-only packets."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import json,hashlib,time,pathlib
import numpy as np
import pilot,analysis211 as A
BASE=pathlib.Path(__file__).resolve().parent;GEN=BASE/'generated'
def fixtures():
 assert [A.finalizer(*x) for x in [(False,True,True),(True,True,False),(True,False,True),(True,True,True)]]==['DISCREPANCY','CAPABILITY_STOP','EXCHANGEABILITY_STOP','PASS']
 rng=np.random.default_rng(29);dev=rng.normal(size=(40,19));test=rng.normal(size=(40,19));dev[:,0]=1;dev[0,1]=np.nan;dev[1,2]=np.inf;test[0,1]=np.nan;test[1,2]=-np.inf
 y=np.repeat([0,1],20);blocks=np.array(['one0']*5+['mixed']*15+['one1']*5+['mixed']*15);groups1=[f'd{i}' for i in range(40)];groups2=[f't{i}' for i in range(40)]
 result=A.evaluate(dev,y,test,y,blocks,groups1,groups2,seed=33,nperm=31,nboot=20)
 temp=GEN/'fixture_export.json';A.export(temp,result);assert json.loads(temp.read_text())['tables']==result['tables']
 for args in [(groups1,groups1),(groups1,groups2[:-1]+[groups2[0]])]:
  try:A.evaluate(dev,y,test,y,blocks,*args,nperm=1,nboot=1);raise AssertionError('leak not rejected')
  except ValueError:pass
 try:A.evaluate(dev,y,test[:,:18],y,blocks,groups1,groups2,nperm=1,nboot=1);raise AssertionError('corruption accepted')
 except ValueError:pass
 # Independent observed table and replay of all maxima for this small fixture.
 zd=pilot.bins(dev,pilot.cuts(dev));zt=pilot.bins(test,pilot.cuts(dev));rng=np.random.default_rng(33);maxima=[]
 for rep in range(32):
  yp=y.copy()
  if rep:
   for b in sorted(set(blocks)):
    ids=np.flatnonzero(blocks==b);yp[ids]=y[rng.permutation(ids)]
  values=[]
  for cols in pilot.MENU:
   cells=zt[:,cols[0]] if len(cols)==1 else 5*zt[:,cols[0]]+zt[:,cols[1]];k=5 if len(cols)==1 else 25
   table=np.array([np.bincount(cells[yp==c],minlength=k) for c in (0,1)]);tot=table.sum(axis=0);exp=tot*.5
   chi=sum((table[c,i]-exp[i])**2/exp[i] for c in (0,1) for i in range(k) if exp[i])
   values.append(chi)
  if rep==0:assert np.allclose(values,[x['chi2'] for x in result['tables']])
  else:maxima.append(max(values))
 assert np.allclose(maxima,result['permutation_maxima'])
 chosen=tuple(A.NAMES.index(x) for x in result['selected_features']);cells=zt[:,chosen[0]] if len(chosen)==1 else 5*zt[:,chosen[0]]+zt[:,chosen[1]];traincells=zd[:,chosen[0]] if len(chosen)==1 else 5*zd[:,chosen[0]]+zd[:,chosen[1]];k=5 if len(chosen)==1 else 25
 probs=[]
 for cell in cells:
  p=[(np.count_nonzero((y==c)&(traincells==cell))+1)/(20+k) for c in (0,1)];probs.append(p[1]/sum(p))
 assert np.allclose(probs,result['predictions']['selected'])
 return {'finalizer_branches':4,'tie_constant_missing_infinite':True,'one_class_blocks':True,'group_leakage_and_duplicate_detection':True,'corruption_shape':True,'direct_tables':190,'independent_permutation_maxima':31,'independent_selected_predictions':40,'export_roundtrip':True}
def rehearsal():
 rows=[json.loads(line) for line in (GEN/'dev_features.jsonl').open()];metadata={(r['cohort'],r['trial']):r for r in json.loads((GEN/'SPLIT.json').read_text())};groups={}
 for r in rows:
  if r['cohort'] not in ('166','O3'):continue
  m=metadata[(r['cohort'],r['trial'])];groups.setdefault((r['cohort'],m['language'],m['book']),[]).append((r,m))
 a=[];b=[]
 for key,items in sorted(groups.items()):
  items.sort(key=lambda x:hashlib.sha256(('211000000|rehearsal|'+x[0]['uid']).encode()).hexdigest());cut=len(items)//2
  a.extend(items[:cut]);b.extend(items[cut:])
 def vals(items):return np.array([r['values'] for r,m in items],float)
 def labels(items):return np.array([int(r['cohort']=='166') for r,m in items])
 def gids(items):return [m['group_digest'] for r,m in items]
 start=time.monotonic();res=A.evaluate(vals(a),labels(a),vals(b),labels(b),[m['language']+'|'+str(m['book']) for r,m in b],gids(a),gids(b))
 A.export(GEN/'rehearsal_export.json',res)
 return {'status':'PASS','train_n':len(a),'test_n':len(b),'permutations':999,'bootstrap_replicates':999,'seconds':time.monotonic()-start,'scope':'development-only rehearsal; never report or interpret its comparison'}
def main():
 f=fixtures();r=rehearsal();(BASE/'REHEARSAL.json').write_text(json.dumps({'fixtures':f,'rehearsal':r},indent=2)+'\n');print(json.dumps({'fixtures':f,'rehearsal':r}))
if __name__=='__main__':main()

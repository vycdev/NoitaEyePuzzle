import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:
 os.environ[k]='1'
import json,sys,hashlib,datetime,collections
import numpy as np
from pathlib import Path
R=Path('results/favoured_set_preflight_20261029'); G=R/'generated'
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
P=BASE/'two_class_deck_20261029/generated/pilot_packets.jsonl'; C=BASE/'two_class_deck_20261029/generated/confirm_packets.jsonl'; U=BASE/'finite_m_redteam_20261029/generated/main_m16.jsonl'
starts=[24,24,24,5,9,5,20,20,20]; groups=[[0,1,2],[3,4],[5],[6,7,8]]
def rows(path):
 with path.open() as f:
  for l in f: yield json.loads(l)
def packet(x):
 # Explicit allowlist: nothing else, including key or plaintext, reaches the estimator.
 return {'S':x['S'],'id':x.get('id','step98-uniform'),'trial':x['trial'],'language':x['language'],'book':x['book']}
def calc(x,seed):
 bodies=x['S']; assert [len(b) for b in bodies]==[98,102,117,101,136,123,118,119,113]
 h=np.array([np.bincount(np.array(b[s:],dtype=int),minlength=83) for b,s in zip(bodies,starts)])
 assert h.shape==(9,83) and h.sum()==876
 # Independent literal counting and fixed mask boundaries.
 literal=[[sum(v==a for v in b[s:]) for a in range(83)] for b,s in zip(bodies,starts)]
 assert np.array_equal(h,literal)
 def select(c): return sorted(range(83),key=lambda a:(-int(c[a]),a))[:41]
 allsel=select(h.sum(axis=0)); sel=[]; hold=[]
 for g in groups:
  test=h[g].sum(axis=0); train=h.sum(axis=0)-test; chosen=select(train)
  sel.append(chosen); hold.append(test)
  # Bijection renaming respects ordering except ties at the selection boundary.
  perm=np.random.default_rng(seed+len(sel)+800000).permutation(83); renamed=np.zeros(83,dtype=int); renamed[perm]=train
  ranked=sorted(train,reverse=True)
  if ranked[40]!=ranked[41]: assert set(select(renamed))==set(perm[chosen])
 assert select(np.zeros(83,dtype=int))==list(range(41))
 counts=np.array(hold); observed=sum(int(counts[i,sel[i]].sum()) for i in range(4)); denom=int(counts.sum())
 rng=np.random.default_rng(seed); r=rng.random((1999,4,83)); ix=np.argpartition(r,40,axis=2)[:,:,:41]
 simulated=np.take_along_axis(np.broadcast_to(counts,(1999,4,83)),ix,axis=2).sum(axis=(1,2))
 p=(1+int((simulated>=observed).sum()))/2000
 return {'id':x['id'],'trial':x['trial'],'language':x['language'],'book':x['book'],'all':allsel,'folds':sel,'heldout_hits':observed,'denominator':denom,'advantage':observed/denom-41/83,'p':p,'stable_intersection':len(set.intersection(*(set(a) for a in sel)))}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def estimate(stage):
 specs=([(P,'TC-m16-L3',32),(P,'UNIFORM-m16',32)] if stage=='pilot' else [(C,'TC-m16-L2',256),(C,'TC-m16-L3',256),(U,None,256)])
 out=[]
 for ci,(path,cell,n) in enumerate(specs):
  candidates=(x for x in rows(path) if cell is None or x.get('id')==cell)
  for i,x in enumerate(candidates):
   if i>=n: break
   y=calc(packet(x),114000000+ci*10000+i); y['cohort']=cell or 'step98-uniform'; out.append(y)
  assert sum(z['cohort']==(cell or 'step98-uniform') for z in out)==n
 dest=G/(stage+'_estimates.jsonl')
 with dest.open('x') as f:
  for x in out: f.write(json.dumps(x,separators=(',',':'))+'\n')
 seal={'file':str(dest),'sha256':digest(dest),'n':len(out),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 (R/(stage.upper()+'_SEAL.json')).write_text(json.dumps(seal,indent=2)+'\n')
 print(seal,flush=True)
def evaluate(stage):
 seal=json.loads((R/(stage.upper()+'_SEAL.json')).read_text()); path=Path(seal['file']); assert digest(path)==seal['sha256']
 estimates=[json.loads(l) for l in path.read_text().splitlines()]; specs=([(P,'TC-m16-L3',32),(P,'UNIFORM-m16',32)] if stage=='pilot' else [(C,'TC-m16-L2',256),(C,'TC-m16-L3',256),(U,None,256)])
 results={}; overlaps=[]; truths=[]
 for path,cell,n in specs:
  name=cell or 'step98-uniform'; ee=[e for e in estimates if e['cohort']==name]; raw=(x for x in rows(path) if cell is None or x.get('id')==cell); oo=[]; meta=[]
  for i,x in enumerate(raw):
   if i>=n: break
   e=ee[i]; assert e['trial']==x['trial']
   if name.startswith('TC-'):
    fav=set(x['key']['favorites']); assert len(fav)==41 and min(fav)>=0 and max(fav)<83
    o=len(fav.intersection(e['all'])); oo.append(o); meta.append({'overlap':o,'language':e['language'],'book':e['book'],'shuffleCross':x['key']['shuffleCross']})
    if stage=='pilot': truths.append(fav); overlaps.append(o)
  def summary(es, os):
   return {'n':len(es),'flags':sum(e['p']<=.01 for e in es),'heldout_advantage_mean':float(np.mean([e['advantage'] for e in es])),'stable_intersection_median':float(np.median([e['stable_intersection'] for e in es])), 'overlap_median':float(np.median(os)) if os else None,'overlap_mean':float(np.mean(os)) if os else None,'overlap_distribution':dict(sorted(collections.Counter(os).items())) if os else None}
  res=summary(ee,oo); res['strata']={}
  for lang in ['en','fi']:
   inds=[i for i,e in enumerate(ee) if e['language']==lang]; res['strata'][lang]=summary([ee[i] for i in inds],[oo[i] for i in inds] if oo else [])
  books=sorted({str(e['book']['id'] if isinstance(e['book'],dict) else e['book']) for e in ee})
  res['book_omissions']={b:summary([e for e in ee if str(e['book']['id'] if isinstance(e['book'],dict) else e['book'])!=b],[oo[i] for i,e in enumerate(ee) if str(e['book']['id'] if isinstance(e['book'],dict) else e['book'])!=b] if oo else []) for b in books}
  if oo:
   res['precision_mean']=float(np.mean(np.array(oo)/41));res['jaccard_mean']=float(np.mean([o/(82-o) for o in oo]));res['random_expected_overlap']=41*41/83;res['mean_advantage_over_random']=float(np.mean(oo)-41*41/83);res['evaluator_diagnostics']={str(z):{'n':sum((len(v['shuffleCross'])==0)==z for v in meta),'median_overlap':float(np.median([v['overlap'] for v in meta if (len(v['shuffleCross'])==0)==z])) if any((len(v['shuffleCross'])==0)==z for v in meta) else None} for z in (True,False)}
  results[name]=res
 if stage=='pilot':
  rng=np.random.default_rng(114099999); null=[]
  for j in range(9999):
   null.append(sum(len(set(rng.choice(83,41,replace=False)) & f) for f in truths))
  p=(1+sum(v>=sum(overlaps) for v in null))/10000
  results['paired_random_p']=p; results['pass']=np.mean(overlaps)>=24 and p<.01 and results['UNIFORM-m16']['flags']<=2
 else:
  results['reading']='ESTIMABLE' if results['step98-uniform']['flags']<=8 and any(results[c]['overlap_median']>=27 and results[c]['flags']>=64 for c in ['TC-m16-L2','TC-m16-L3']) else 'WEAK / NOT ESTABLISHED'
 (R/(stage.upper()+'.json')).write_text(json.dumps(results,indent=2)+'\n'); print(json.dumps({k:v for k,v in results.items() if k in ['paired_random_p','pass','reading']}),flush=True)
if __name__=='__main__':
 stage,action=sys.argv[1:]; {'estimate':estimate,'evaluate':evaluate}[action](stage)

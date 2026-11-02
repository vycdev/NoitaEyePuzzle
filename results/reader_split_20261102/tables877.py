from common877 import *
from pipeline877 import *
import numpy as np
from scipy.stats import beta,t as student
SCALARS=['S2','E8','Omega','R','J','M','largest','n5','passages','extras','closures','closures_m','noncommuting','triangle','triangle_fail','WF','WN','support_span','guards','selected_guards','proposal_count','bank_price']
EVENTS=['CMm','CMm5','CM5F','LATE4','LATE5','LATE5_only_S2_high','gap2_le5','gap4_ge26','gap_box','box_LATE5','JOINT51']
def ev(v):
 n=len(v);k=int(sum(v));return dict(k=k,n=n,rate=k/n if n else None,exact95=[float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.])
def desc(v,target=None):
 v=[x for x in v if x is not None]
 if not v:return dict(n=0)
 z=dict(n=len(v),mean=float(np.mean(v)),median=float(np.median(v)),min=min(v),max=max(v),central95=np.quantile(v,[.025,.975]).tolist())
 if target is not None:z.update(Eye=target,le=ev([x<=target for x in v]),ge=ev([x>=target for x in v]))
 return z
EYE=read(ROOT/'results/marathon51_20261102/EYE_COMPARATOR.json')['values']
def summary(v):
 z=dict(n=len(v),events={e:ev([bool(r[e])for r in v])for e in EVENTS},scalars={f:desc([r.get(f)for r in v],EYE.get(f))for f in SCALARS},bins=[desc([r['bins'][j]for r in v],target)for j,target in enumerate(EYE['bins'])],gaps=[desc([r['gaps'][j]for r in v],target)for j,target in enumerate(EYE['gaps'])])
 om=[r['Omega']for r in v if r['Omega']is not None];mid=(sum(x<EYE['Omega']for x in om)+.5*sum(x==EYE['Omega']for x in om))/len(om)if om else None;z['Omega_placement']=2*min(mid,1-mid)if mid is not None else None
 z['n5_histograms']=dict(collections.Counter(canon(r['hist'])for r in v));return z

def load(stage,nulls=False):
 rs=[]
 for slot in [0,1]:
  folder=G/stage/('part'+str(slot));rs+=list(lines(folder/'rows.jsonl'))
  if nulls and(folder/'null_rows.jsonl').exists():rs+=list(lines(folder/'null_rows.jsonl'))
 return rs

def contrasts(rs):
 out={};maps={a:{r['trial']:r for r in rs if r['id']==a}for a in PRIMARY};shared=sorted(set.intersection(*(set(v)for a,v in maps.items()if a!='I_ARC_SB3L')))
 for text in TEXTS+['pooled']:
  ts=TEXTS if text=='pooled'else[text]
  for bits,name in [(1,'N'),(2,'F'),(4,'B'),(3,'FN'),(5,'BN'),(6,'BF'),(7,'BFN')]:
   nf=bits.bit_count()
   for ep in ['LATE5','CMm5','gap2','gap4']:
    vals=[]
    for trial in shared:
     v=0
     for ci,c in enumerate(CELLS):
      sign=math.prod(1 if ci&(1<<j)else-1 for j in range(3)if bits&(1<<j))
      for tt in ts:
       r=maps[c+'_'+tt][trial];x=r['gaps'][0 if ep=='gap2'else 2]if ep.startswith('gap')else r[ep];v+=sign*x/(2**(3-nf)*len(ts))
     vals.append(v)
    mean=float(np.mean(vals));se=float(np.std(vals,ddof=1)/math.sqrt(len(vals)));q=float(student.ppf(.975,len(vals)-1));p=float(2*student.sf(abs(mean/se),len(vals)-1))if se else(1. if mean==0 else 0.)
    out[text+':'+name+':'+ep]=dict(effect=mean,CI95=[mean-q*se,mean+q*se],p_descriptive=p,n=len(vals))
 return out

def select_nulls():
 rs=load('main');g=primitives(rs);arms=['111_'+t for t in TEXTS];candidates=[]
 for c in CELLS:
  if any(all(g['groups'][c+'_'+t][e]/g['groups'][c+'_'+t]['n']>=.5*g['groups']['111_'+t][e]/g['groups']['111_'+t]['n']for e in ['LATE5','CMm5'])and g['pairs'][c+'_'+t+':000_'+t]['p']<.002 for t in TEXTS):
   candidates.append(c);arms +=[c+'_'+t for t in TEXTS]
 alloc=read(D/'ALLOCATION.json');alloc.update(null_arms=sorted(set(arms)),pre_null_candidates=candidates);write(D/'ALLOCATION.json',alloc);write(D/'MAIN_PRE_NULL.json',g);checkpoint('main_parents_complete',null_arms=alloc['null_arms'])

def tables(stage='main'):
 rs=load(stage,stage=='main');g=primitives(rs);power=read(D/'POWER.json')['passed'];g['label']=decide(g,controls=read(D/'CONTROLS.json')['passed'],powered=power);g['report_only']={}
 gg=g['groups'];g['report_only']['NAMING_NEEDED']=all(gg['110_'+t]['LATE5']/gg['110_'+t]['n']<.25*gg['111_'+t]['LATE5']/gg['111_'+t]['n']for t in TEXTS)
 g['report_only']['NAMING_NEEDED_CP']=all(quarter(gg['110_'+t]['LATE5'],gg['110_'+t]['n'],gg['111_'+t]['LATE5'],gg['111_'+t]['n'])for t in TEXTS)
 if'11C_SB3L'in gg:g['report_only']['LETTERS_NOT_NEEDED']=gg['11C_SB3L']['LATE5']/gg['11C_SB3L']['n']>=.5*gg['111_SB3L']['LATE5']/gg['111_SB3L']['n']
 groups={}
 for a in sorted(set(r['id']for r in rs)):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)];groups[a+'/'+lang]=summary(v)
 full=G/(stage+'_full_tables.json');write(full,dict(groups=groups,verdict=g));compact={a:{f:z[f]for f in ['n','events','Omega_placement']}|dict(scalars={k:{s:v for s,v in x.items()if s in ['mean','median','min','max']}for k,x in z['scalars'].items()},bins=[x.get('median')for x in z['bins']],gaps=[x.get('mean')for x in z['gaps']])for a,z in groups.items()}
 write(D/(stage.upper()+'_COMPACT.json'),compact);write(D/(stage.upper()+'_VERDICT.json'),g);write(D/(stage.upper()+'_TABLES.json'),dict(path=str(full.relative_to(ROOT)),sha256=sha(full),bytes=full.stat().st_size));write(D/(stage.upper()+'_CONTRASTS.json'),contrasts(rs));return g
if __name__=='__main__':select_nulls()if sys.argv[1]=='select'else tables(sys.argv[1]if len(sys.argv)>1 else'main')

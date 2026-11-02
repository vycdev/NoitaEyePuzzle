from pipeline879 import *
import numpy as np
SCALARS=['S2','E8','Omega','R','J','M','largest','n5','passages','extras','closures','closures_m','noncommuting','triangle','triangle_fail','guards','selected_guards','price_bits']
EVENTS=['CMm','CMm5','CM5F','LATE4','LATE5','LATE5_only_S2_high','gap2_le5','gap4_ge26','gap_box','box_LATE5','JOINT51']
EYE=read(ROOT/'results/marathon51_20261102/EYE_COMPARATOR.json')['values']
def ev(v):
 n=len(v);k=int(sum(v));return dict(k=k,n=n,rate=k/n if n else None,exact95=[float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.])
def desc(v,target=None):
 v=[x for x in v if x is not None]
 if not v:return dict(n=0)
 z=dict(n=len(v),mean=float(np.mean(v)),median=float(np.median(v)),min=min(v),max=max(v),central95=np.quantile(v,[.025,.975]).tolist())
 if target is not None:z.update(Eye=target,le=ev([x<=target for x in v]),ge=ev([x>=target for x in v]))
 return z

def summary(v):
 z=dict(n=len(v),events={e:ev([bool(r[e])for r in v])for e in EVENTS},scalars={k:desc([r.get(k)for r in v],EYE.get(k))for k in SCALARS},bins=[desc([r['bins'][j]for r in v],target)for j,target in enumerate(EYE['bins'])],gaps=[desc([r['gaps'][j]for r in v],target)for j,target in enumerate(EYE['gaps'])],first_failure=dict(collections.Counter(r['LATE5_first_fail']for r in v)))
 om=[r['Omega']for r in v if r['Omega']is not None];mid=(sum(x<EYE['Omega']for x in om)+.5*sum(x==EYE['Omega']for x in om))/len(om)if om else None;z['Omega_placement']=2*min(mid,1-mid)if mid is not None else None
 z['weighted_gap23']=dict(by_language={l:desc([2*r['gaps'][0]+r['gaps'][1]for r in v if r['language']==l],34.29 if l=='en'else 41.11)for l in ['en','fi']},outside_869_bound=any(r.get('d',3)<3 for r in v))
 z['component_histograms']=dict(collections.Counter(canon(r['hist'])for r in v));return z

def load(stage):return[r for p in sorted((G/stage).glob('part*/rows.jsonl'))for r in lines(p)]
def make(stage):
 checkpoint('tables_'+stage+'_before');rs=load(stage);groups={}
 for a in sorted(set(r['id']for r in rs)):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if v:groups[a+'/'+lang]=summary(v)
 full=G/(stage+'_full_tables.json');write(full,groups)
 compact={a:dict(n=z['n'],events={e:z['events'][e]['k']for e in EVENTS},medians={f:q.get('median')for f,q in z['scalars'].items()},means={f:q.get('mean')for f,q in z['scalars'].items()},bins=[q['median']for q in z['bins']],gaps=[q['mean']for q in z['gaps']],Omega_placement=z['Omega_placement'],first_failure=z['first_failure'],weighted_gap23=z['weighted_gap23'])for a,z in groups.items()}
 write(D/(stage.upper()+'_COMPACT.json'),compact);write(D/(stage.upper()+'_TABLES.json'),dict(path=str(full.relative_to(ROOT)),sha256=sha(full),bytes=full.stat().st_size))
 if stage in ['pilotA','mainA','confirmation']:
  part='A'if stage in ['pilotA','mainA']else'B';sel=read(D/'SELECTION.json')['selected']if part=='B'else None;alloc=read(D/'ALLOCATION.json');z=primitive(rs,part,sel)
  counts=[len([r for r in rs if r['id']==a])for a in([c+'_'+t for c in ACELLS for t in TEXTS]if part=='A'else[c+'_'+t for c in sel+['G3W3']for t in TEXTS])]
  complete=all(n==(128 if stage=='pilotA'else 1024) for n in counts)
  z.update(label=decide(z,part,sel,controls=read(D/'CONTROLS.json')['passed']and read(D/'CONTROLS_GRID.json')['passed']and read(D/'LAW.json')['passed'],complete=complete,powered=alloc[part+'_powered'],reachable=alloc['reachable']),complete=complete,part=part,selected=sel)
  # All ratio corners, CP endpoints and exact p values remain reviewable.
  ratios={}
  for c in([f'A{F}K1'for F in [0,1]]if part=='A'else sel):
   for t in TEXTS:
    a=c+'_'+t;b=(f'A{c[1]}W1'if part=='A'else'G3W3')+'_'+t;x=z['groups'][a];y=z['groups'][b];k=x['LATE5'];n=x['n'];j=y['LATE5'];m=y['n']
    ratios[a]=dict(reference=b,LATE5_ratio=(k/n)/(j/m)if j else None,CMm5_ratio=(x['CMm5']/n)/(y['CMm5']/m)if y['CMm5']else None,below_quarter_CP=quarter(k,n,j,m),upper=.999,lower=.001,candidate_upper=float(beta.ppf(.999,k+1,n-k))if k<n else 1.,reference_lower=float(beta.ppf(.001,j,m-j+1))if j else 0.)
  z['ratio_corners']=ratios;write(D/('VERDICT_'+part+'.json'),z)
 if stage=='grid':
  sel=select([r for r in rs if not r['control']and r['id'].split('_')[0]in GRID]);write(D/'SELECTION.json',dict(selected=sel,source_stage='grid',input_rows={str(p.relative_to(ROOT)):sha(p)for p in sorted((G/'grid').glob('part*/rows.jsonl'))},rule='largest LATE5,then CMm5,then smaller w;no confirmation read',counts={c:dict(LATE5=sum(r['LATE5']for r in rs if r['id']==c+'_SB3L'),CMm5=sum(r['CMm5']for r in rs if r['id']==c+'_SB3L'))for c in GRID}))
 checkpoint('tables_'+stage+'_complete',rows=len(rs));return compact
if __name__=='__main__':make(sys.argv[1])

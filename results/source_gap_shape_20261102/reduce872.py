from common872 import *
import numpy as np
from scipy.stats import binomtest,beta,chi2
EVENTS=['CMm','CMm5','CM5F','LATE4','LATE5','region','region_LATE5']
SCALARS=['S2','E8','Omega','R','J','M','largest','passages','closures','closures_m','W','occupancy_chi']
def paired(a,b,field,direction=1):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());w=l=0
 for t in ts:
  x,y=aa[t],bb[t];assert x.get('language')==y.get('language');d=direction*(x[field]-y[field]);w+=d>0;l+=d<0
 return dict(n=len(ts),wins=int(w),losses=int(l),ties=len(ts)-w-l,p=float(binomtest(w,w+l,.5,alternative='greater').pvalue)if w+l else 1.)
def summary(rs):
 assert rs
 out=dict(n=len(rs),mean={},median={},events={})
 for f in SCALARS:
  v=[r[f]for r in rs if r[f]is not None];out['mean'][f]=float(np.mean(v))if v else None;out['median'][f]=float(np.median(v))if v else None
 out['mean_gaps']=np.mean([r['gap_counts']for r in rs],axis=0).tolist();out['mean_bins']=np.mean([r['bins']for r in rs],axis=0).tolist();out['median_bins']=np.median([r['bins']for r in rs],axis=0).tolist()
 for f in EVENTS:
  k=sum(r[f]for r in rs);n=len(rs);out['events'][f]=dict(k=k,n=n,rate=k/n,exact95=[float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.])
 v=[r['Omega']for r in rs if r['Omega']is not None];target=60/132;p=(sum(x<target for x in v)+.5*sum(x==target for x in v))/len(v);out['Omega_two_sided_placement']=min(1.,2*min(p,1-p))
 counts=np.sum([r['occupancy']for r in rs],axis=0);expected=counts.sum()/83;chi=float(((counts-expected)**2/expected).sum());p=float(chi2.sf(chi,82));ratio=float(max(counts)/min(counts))if min(counts)>0 else 1e100
 out['pooled_occupancy']=dict(counts=counts.tolist(),chi_square=chi,p=p,max_min_ratio=ratio,flat=ratio<=1.25 and p>=.002,all83_packets=sum(r['all83']for r in rs))
 for f in ['admission_rejection','language_bpc','language_cost','alignment_correction','squares','restart_fraction']:
  v=[r[f]for r in rs if f in r];
  if v:out['mean'][f]=float(np.mean(v))
 out['inexact_closures']=sum(not r['closures_exact']or not r['closures_m_exact']for r in rs)
 return out
def tables(rows):
 assert len({(r['trial'],r['arm'])for r in rows})==len(rows)
 by={(r['trial'],r['arm']):r for r in rows}
 for r in rows:
  assert r['closures_exact']and r['closures_m_exact'],'inexact closure count'
  if r['arm'].endswith('_NULL'):
   parent=by[r['trial'],r['arm'].removesuffix('_NULL')]
   assert r['null']['parent_arm']==parent['arm']and r['null']['parent_hash']==parent['packet_hash'],'wrong-machine null'
 groups={}
 for a in sorted({r['arm']for r in rows}):
  for lang in ['all','en','fi']:
   rr=[r for r in rows if r['arm']==a and(lang=='all'or r.get('language')==lang)]
   if rr:groups[a+'/'+lang]=summary(rr)
 return dict(groups=groups)
def region(g):return all(a<=x<=b for x,(a,b)in zip(g,read(D/'PROTOCOL.json')['region']))
def source_label(rows,selected,eligible,stage1,pilot=None,controls=True,complete=True,powered=True):
 if not controls:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 if not powered:return 'UNPOWERED'
 if not eligible:return 'NO_TEXT'
 a=[r for r in rows if r['arm']==f'C{selected}_I_ARC'];b=[r for r in rows if r['arm']=='SB3L_I_ARC'];nn=[r for r in rows if r['arm']==f'C{selected}_I_ARC_NULL'];g=summary(a);h=summary(b)
 inside=region(g['mean_gaps']);keep=all(g['events'][f]['rate']>=.5*h['events'][f]['rate']for f in ['CMm5','LATE5'])
 ga=[dict(r,g2=r['gap_counts'][0],g4=r['gap_counts'][2])for r in a];gb=[dict(r,g2=r['gap_counts'][0],g4=r['gap_counts'][2])for r in b]
 if inside and paired(ga,gb,'g2',-1)['p']<.002 and paired(ga,gb,'g4')['p']<.002 and keep and paired(a,nn,'LATE5')['p']<.002:return 'SOURCE_JOINS'
 if inside and not keep:return 'SOURCE_COSTS_LATE'
 check=rows if pilot is None else pilot
 above=all(np.mean([r['W']for r in check if r['arm']==f'C{k}_I_ARC'and r['language']==lang])>31 for k in eligible for lang in ['en','fi'])
 corr=all(stage1['groups'][str(A)]['alignment_correction']>31-stage1['groups'][str(A)]['bound']for A in [27,30])
 # Selected main mean must independently remain above31 on both alphabets.
 mainabove=all(np.mean([r['W']for r in a if r['language']==lang])>31 for lang in ['en','fi'])
 return 'SOURCE_CANNOT'if above and corr and mainabove else'SOURCE_MIXED'
def walk_label(rows,selected):
 rs=[r for r in rows if r['arm']==f'S{selected}'];g=summary(rs)
 return 'WALK_FITS'if region(g['mean_gaps'])and g['median']['S2']>=45 and g['mean']['closures']>=55 and g['pooled_occupancy']['flat']else'WALK_MISSES'
def report(z,labels):
 lines=['Labels: '+canon(labels),'','|Cell|n|gaps2,3,4|2g2+g3|S2 median|closures mean|CMm5|LATE5|','|---|---:|---|---:|---:|---:|---:|---:|']
 for a,g in z['groups'].items():
  if a.endswith('/all'):lines.append('|'+a[:-4]+'|'+str(g['n'])+'|'+', '.join(f'{x:.3f}'for x in g['mean_gaps'][:3])+'|'+f"{g['mean']['W']:.3f}|{g['median']['S2']}|{g['mean']['closures']:.3f}|{g['events']['CMm5']['k']}|{g['events']['LATE5']['k']}|")
 return '\n'.join(lines)+'\n'

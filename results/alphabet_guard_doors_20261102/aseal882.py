from study882 import *
import numpy as np
from tables882 import summary
def load(stage):return[r for p in sorted((G/stage).glob('part*/rows.jsonl'))for r in lines(p)]
def compact(rs):
 out={}
 for a in sorted(set(r['id']for r in rs)):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)];z=summary(v);out[a+'/'+lang]=dict(n=len(v),events={e:q['k']for e,q in z['events'].items()},medians={f:q.get('median')for f,q in z['scalars'].items()},means={f:q.get('mean')for f,q in z['scalars'].items()},bins=[q['median']for q in z['bins']],gaps=[q['mean']for q in z['gaps']],Omega_placement=z['Omega_placement'],first_failure=z['first_failure'])
 return out
if __name__=='__main__':
 stage=sys.argv[1];checkpoint('tables_'+stage+'_before');rs=load(stage);write(D/(stage.upper()+'_COMPACT.json'),compact(rs))
 if stage=='mainA':
  z=primitive(rs,'A');complete=all(z['groups'][c+'_'+t]['n']==1024 for c in ACELLS for t in TEXTS)and all(z['groups'][f'A{F}K1_'+t+'_NULL']['n']==512 for F in [0,1]for t in TEXTS);z.update(label=decide(z,'A',complete=complete),complete=complete);write(D/'VERDICT_A.json',z)
 checkpoint('tables_'+stage+'_complete',rows=len(rs))

"""Late descriptive exact accounting: Jtrue=represented+split surplus-merge surplus."""
from core752 import *
def decompose(planted,detected,n=1027):
 u=UF(n);d=UF(n)
 for a,b in planted:u.join(a,b)
 for a,b in detected:d.join(a,b)
 truth=[g for g in u.groups()if len(g)>1];dg=[g for g in d.groups()if len(g)>1];at={p:i for i,g in enumerate(dg)for p in g};inc=[];classes_in=collections.Counter()
 for g in truth:
  counts=collections.Counter(at[p]for p in g if p in at);hits=[i for i,k in counts.items()if k>=2];inc.append(len(hits));classes_in.update(hits)
 represented=sum(k>0 for k in inc);splits=sum(max(0,k-1)for k in inc);merges=sum(k-1 for k in classes_in.values());true=len(classes_in);assert true==represented+splits-merges
 return dict(represented_classes=represented,split_J_surplus=splits,merged_J_surplus=merges,true_J=true,nontrue_J=len(dg)-true,J=len(dg))
def build(base=P):
 a=decompose([(0,1),(0,2),(0,3)],[(0,1),(2,3)],4);assert a==dict(represented_classes=1,split_J_surplus=1,merged_J_surplus=0,true_J=2,nontrue_J=0,J=2)
 b=decompose([(0,1),(2,3)],[(0,1),(1,2),(2,3)],4);assert b==dict(represented_classes=2,split_J_surplus=0,merged_J_surplus=1,true_J=1,nontrue_J=0,J=1)
 save('SPLIT_ATTRIBUTION_CONTROL.json',dict(status='PASS',fixtures=dict(split=a,merge=b),identity='Jtrue=represented_classes+split_J_surplus-merged_J_surplus'),base)
 old={(r['trial'],r['id']):r for r in stream(G/'retention_rows.jsonl')};rr=[]
 for p in stream(G/'main/packets.jsonl'):
  if p['control']:continue
  v=decompose(ES,edges(p['H']));r=old[p['trial'],p['id']];assert v['true_J']==r['J_true'];assert v['J']==r['J'];rr.append(dict(**v,trial=p['trial'],id=p['id'],book=p['book']['book'],language=p['language'],CM=r['CM']))
 out={}
 for m in MAIN:
  for subset in ('all','CM'):
   v=[r for r in rr if r['id']==m and(subset=='all'or r['CM'])];tags=[(r['language'],r['book'])for r in v]
   out[m+'/'+subset]=dict(n=len(v),blocks_with_extra_J_from_splits=sum(r['split_J_surplus']>0 for r in v),metrics={f:boot([r[f]for r in v],tags)for f in ('represented_classes','split_J_surplus','merged_J_surplus','true_J','nontrue_J','J')}if v else{})
 z=dict(status='LATE_DESCRIPTIVE',groups=out,identity='Jtrue=represented_classes+split_J_surplus-merged_J_surplus; J=Jtrue+nontrue_J',scope='Original planted MAP classes, as in pinned750 retention. A class contributes a true pair only with>=2 members in a detected component. A split that merely trims or loses positions need not add J.',all_stored_Jtrue_equal=len(rr),new_draws=0,label_or_weight_influence=False);save('SPLIT_ATTRIBUTION.json',z,base);return z
if __name__=='__main__':build()

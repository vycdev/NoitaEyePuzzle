"""Frozen report-only tie decomposition and saved-row stratum reducers."""
from base762 import *
import fence762 as F
import decision762 as V
def saved_pair_summary(rs,a,b):
 av,bv=V.join(rs,a,b)
 return dict(n=len(av),CM=paired([r['CM'] for r in av],[r['CM'] for r in bv]),NOBIN=paired([r['NOBIN'] for r in av],[r['NOBIN'] for r in bv]),arm_rates={arm:{f:event([r[f] for r in rr]) for f in ['CM','NOBIN']} for arm,rr in [(a,av),(b,bv)]})
def tie_origins(packets):
 c=collections.defaultdict(lambda:np.zeros((5,3,2),dtype=np.int64));base=set(S.BASE)
 # Original83 direct sites, remaining imposed closure, and natural equality are
 # disjoint classes; base-implied indirect ties belong to other imposed.
 for q in packets:
  if q['control'] or q['id'] not in ['K0_F4_w2','R_6_3_F4_w2']:continue
  p=F.plan(2);ids=p['ids'];a=c[q['id']]
  for i,j,f in S.TREE:
   for lag in range(1,65):
    t=f+lag
    if t>=min(L[i],L[j]) or q['pt'][i][t]!=q['pt'][j][t]:continue
    b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4
    typ=0 if (i,j,t) in base else 1 if ids[OFF[i]+t]==ids[OFF[j]+t] else 2
    a[b,typ,0]+=1;a[b,typ,1]+=q['S'][i][t]==q['S'][j][t]
 out={}
 for arm,a in c.items():
  out[arm]=[{typ:dict(plaintext_ties=int(a[b,j,0]),ciphertext_returns=int(a[b,j,1]),return_rate=float(a[b,j,1]/a[b,j,0]) if a[b,j,0] else None,exact95=list(interval(int(a[b,j,1]),int(a[b,j,0])))) for j,typ in enumerate(['imposed_sites','other_imposed','natural'])} for b in range(5)]
 return dict(status='DESCRIPTIVE',classes='direct83 site / all other imposed closure equality / natural plaintext tie',note='Ciphertext equalities from unequal plaintext are counted separately by the caller; rates cluster by source and are descriptive pooled opportunities.',arms=out)
def stage1():
 clock('stage1_start');rs=list(rows(OLD/'generated/main/rows.jsonl'));source_stats={}
 for s in rows(OLD/'generated/main/sources.jsonl'):
  if s['w']==2:source_stats[s['trial']]=max(collections.Counter(sum(s['pt'],[])).values())
 vals=sorted(source_stats.values());q1=vals[len(vals)//3];q2=vals[2*len(vals)//3];out={}
 # V.join checks key, parent and source identity; w1/w2 pairing has deliberately
 # different sources but the same trial/book. Use inherited trial join there.
 for b in ['K0_w2','K0_w1']:
  for scope in ['all','language','book','literal_source_class_size']:
   def key(r):
    if scope=='all':return 'all'
    if scope=='language':return r['language']
    if scope=='book':return str(r['book'])
    x=source_stats.get(r['trial']);return 'low' if x<=q1 else 'middle' if x<=q2 else 'high'
   for k in sorted({key(r) for r in rs if r['id']=='R_6_3_w2'}):
    sub=[r for r in rs if key(r)==k];av,bv=V759.join(sub,'R_6_3_w2',b)
    if not av:continue
    out[b+'/'+scope+'/'+k]=dict(n=len(av),CM=paired([r['CM'] for r in av],[r['CM'] for r in bv]),NOBIN=paired([r['NOBIN'] for r in av],[r['NOBIN'] for r in bv]),arm_rates={arm:{f:event([r[f] for r in rr]) for f in ['CM','NOBIN']} for arm,rr in [('R_6_3_w2',av),(b,bv)]})
 gates={}
 for arm in ['K0_w2','R_6_3_w2','K0_w1']:
  sub=[r for r in rs if r['id']==arm]
  gates[arm]=dict(n=len(sub),gates={g:event([r['gates'][g] for r in sub]) for g in sub[0]['gates']},bin1=event([r['bins'][0]<=6 for r in sub]),everything_except_bin1=event([all(v for g,v in r['gates'].items() if g!='bin1') for r in sub]),NOBIN=event([r['NOBIN'] for r in sub]),floors_plus_S2=event([r['joint'] and r['gates']['S2_band'] for r in sub]))
 result=dict(status='REPORT_ONLY',source_stratum_definition='largest actual same-symbol plaintext class among all1027 positions, tertile cutpoints on savedw2 sources',cutpoints=[q1,q2],imposed_closure_size_strata='constant within w; no withinw2 variation',comparisons=out,gates=gates)
 save('SAVED759_DISCORDANCES.json',result);clock('stage1_complete');return result

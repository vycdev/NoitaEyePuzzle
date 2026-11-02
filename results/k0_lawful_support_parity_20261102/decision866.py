"""Complete row validation, paired exact tests and the frozen first-match rule."""
from common866 import *
import numpy as np
from scipy.stats import beta,binom
from functools import lru_cache
PRIMARY=['K0P_F1L','K0P_FSL','K0_F1L','K0_FSL','I_ARC']
NULL_PARENTS=PRIMARY[:2];REPORT=['K0PC_F1L','K0PC_FSL']
LABELS=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','NOT_BUILT','K0P_JOINS','K0P_MISSES','K0P_LATE_ONLY','K0P_MIXED']
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5)) if w+l else 1.
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None
def mid(v,t):return (sum(x<t for x in v)+.5*sum(x==t for x in v))/len(v) if len(v) else None
def place(v,t):
 m=mid(v,t);return 2*min(m,1-m) if m is not None else None
def exact_decimal(w,l):
 import decimal
 n=w+l
 if not n:return '1'
 term=math.comb(n,w);s=term
 for j in range(w,n):term=term*(n-j)//(j+1);s+=term
 with decimal.localcontext() as c:
  c.prec=36;return str(decimal.Decimal(s)/(decimal.Decimal(2)**n))
def paired(rs,a,b,ep,lang='all'):
 av={r['trial']:r for r in rs if r['id']==a and(lang=='all' or r['language']==lang)}
 bv={r['trial']:r for r in rs if r['id']==b and(lang=='all' or r['language']==lang)}
 c=[0]*4
 for t in sorted(av.keys()&bv.keys()):
  x,y=av[t],bv[t]
  assert all(x[f]==y[f] for f in ['trial','index','stage','book','language']), 'paired trial/book'
  if x['text_kind']==y['text_kind']:assert x['source_hash']==y['source_hash'], 'paired source'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'], 'wrong null machine'
  c[2*bool(x[ep])+bool(y[ep])]+=1
 return dict(n=sum(c),cells=c,wins=c[2],losses=c[1],p=tail(c[2],c[1]),p_reverse=tail(c[1],c[2]),p_two=min(1.,2*min(tail(c[2],c[1]),tail(c[1],c[2]))))
def primitive(rs):
 count={a:sum(r['CMm5'] for r in rs if r['id']==a) for a in NULL_PARENTS}
 K=max(NULL_PARENTS,key=lambda a:(count[a],a=='K0P_F1L'))
 pairs={}
 for a in NULL_PARENTS:
  for b in [a.replace('K0P','K0'),a+'_NULL','I_ARC']:
   pairs[a+':'+b]={e:paired(rs,a,b,e) for e in ['CMm5','LATE5']}
 return dict(K=K,corner_counts=count,pairs=pairs,Omega={a:place([r['Omega'] for r in rs if r['id']==a and r['Omega'] is not None],60/132) for a in NULL_PARENTS})
def decide(z,controls=True,complete=True,powered=True,built=True):
 if not controls:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 if not powered:return 'UNPOWERED'
 if not built:return 'NOT_BUILT'
 a=z['K'];parent=a.replace('K0P','K0');pp=z['pairs'][a+':'+parent];pn=z['pairs'][a+':'+a+'_NULL'];pa=z['pairs'][a+':I_ARC']
 late=pp['LATE5']['p']<.002;cm=pp['CMm5']['p']<.002
 if late and cm and all(pn[e]['p']<.002 and pa[e]['p_reverse']>=.01 for e in ['CMm5','LATE5']) and z['Omega'][a] is not None and z['Omega'][a]>.02:return 'K0P_JOINS'
 if not late:return 'K0P_MISSES'
 if not cm:return 'K0P_LATE_ONLY'
 return 'K0P_MIXED'
def rowcheck(r,stage,plans):
 assert r['stage']==stage and r['trial']>=866000000
 a=r['id'].removesuffix('_NULL');assert a in PRIMARY+REPORT
 kind='SB3L' if a=='I_ARC' else 'F1L' if a.endswith('F1L') else 'FSL'
 assert r['text_kind']==kind and r['settling']==(3 if a=='I_ARC' else 0), 'wrong text'
 assert r['plan_hash']==plans[kind], 'wrong source plan'
 assert r['M']==r['merged_windows'] and r['n5']==r['component_sizes'].count(5)
 ss=r['component_sizes'];assert r['R']==sum(ss) and r['J']==len(ss) and r['largest']==max(ss,default=0)
 assert r['class_histogram']==dict(Counter(map(str,ss)))
 bins=[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 assert r['bins']==bins and r['S2']==sum(r['lag'][:32])
 assert r['E8']==(sum(r['lag'][:8])/r['S2'] if r['S2'] else None)
 assert r['gap_counts']==r['gaps64'][:11] and r['gaps_total64']==sum(r['gaps64'])
 assert r['Omega']==(sum(r['gap_counts'][1::2])/sum(r['gap_counts']) if sum(r['gap_counts']) else None), 'Omega off by one'
 nf=r['doubles']==0 and 45<=r['S2']<=95 and bins[0]<=6 and bins[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 assert r['MF']==mf and r['CMm']==(nf and mf) and r['CMm5']==(nf and mf and r['largest']<=5)
 assert r['LATE5']==(45<=r['S2']<=95 and bins[0]<=6 and bins[1]>=8 and bins[2]<=24 and bins[3]>=28 and bins[4]<=24)
 assert r['LATE4']==(bins[3]>=28 and bins[2]<=24)
 assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']])
def validate(rs,counts,stage,plans):
 assert dict(Counter(r['id'] for r in rs))==counts, 'counts first'
 assert len({(r['trial'],r['id']) for r in rs})==len(rs), 'duplicate rows'
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  rowcheck(r,stage,plans)
  if r['id'].endswith('_NULL'):assert by[r['trial'],r['id'][:-5]]['packet_hash']==r['parent_hash'], 'wrong null machine'
 prim=[{r['trial'] for r in rs if r['id']==a} for a in PRIMARY if a in counts]
 assert not prim or all(ts==prim[0] for ts in prim), 'dropped paired trial'
 return True
def packetcheck(p,r):
 from law866 import audit
 assert all(p[f]==r[f] for f in ['trial','id','index','stage','book','language','packet_hash','source_hash','plan_hash','text_kind'])
 if p['control']:return
 assert p['key_hash']==digest(p['key']) and p['source_hash']==digest(p['pt'])
 assert p['packet_hash']==digest([p['trial'],p['id'],p['stage'],p['key_hash'],p['source_hash'],p['S']])
 if p['id'].startswith('K0P'):audit(p['key'])
def finalizer(rs,counts,stage,plans,packets=None,**state):
 try:
  validate(rs,counts,stage,plans)
  if packets is not None:
   by={(r['trial'],r['id']):r for r in rs}
   for p in packets:packetcheck(p,by[p['trial'],p['id']])
  z=primitive(rs);label=decide(z,**state)
  return dict(label=label,primitives=z)
 except (AssertionError,ValueError,KeyError) as e:return dict(label='FAILED_CONTROL',reason=str(e))
def render(result):return canonical(result)+'\n'

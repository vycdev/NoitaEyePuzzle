"""Frozen first-match rule. Ratio tests use conservative exact binomial bounds."""
from common870 import *
import numpy as np
from scipy.stats import beta,binom
from functools import lru_cache
SUPPORT=['K0P','K0Q'];DELAY=[0,3];READER=['FIXED','IRREG'];TEXT=['F1L','FSL','SB3L']
PRIMARY=[f'{s}_D{d}_{r}_{t}' for s in SUPPORT for d in DELAY for r in READER for t in TEXT]+['I_ARC']
SIDE=['K0Q_D0_FIXED_F1L','K0Q_D0_FIXED_FSL'];SIDE_SB='K0Q_D0_FIXED_SB3L'
LABELS=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','NOT_BUILT','K0_JOINS','K0_CANNOT','TEXT_ONLY','BRIDGE_MIXED']
def factors(a):
 a=a.removesuffix('_NULL')
 if a=='I_ARC':return ('I_ARC',3,'IRREG','SB3L')
 s,d,r,t=a.split('_');return s,int(d[1:]),r,t
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5)) if w+l else 1.
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None
def mid(v,t):return (sum(x<t for x in v)+.5*sum(x==t for x in v))/len(v) if v else None
def place(v,t):
 m=mid(v,t);return 2*min(m,1-m) if m is not None else None
@lru_cache(None)
def quarter_significant(k,n,j,m,alpha=.002):
 # Under the composite null p_K >= .25 p_arc, simultaneous one-sided
 # Clopper-Pearson bounds reject with probability at most alpha, regardless
 # of dependence within paired trials. This is deliberately conservative.
 upper=float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.
 lower=float(beta.ppf(alpha/2,j,m-j+1)) if j else 0.
 return upper<.25*lower
def ratio_p(k,n,j,m,ratio=.25):
 from scipy.optimize import brentq
 def gap(alpha):
  up=beta.ppf(1-alpha/2,k+1,n-k) if k<n else 1.
  lo=beta.ppf(alpha/2,j,m-j+1) if j else 0.
  return up-ratio*lo
 if gap(.999999)>=0:return 1.
 return float(brentq(gap,1e-14,.999999,xtol=1e-12))
def paired(rs,a,b,ep):
 av={r['trial']:r for r in rs if r['id']==a};bv={r['trial']:r for r in rs if r['id']==b};c=[0]*4
 for t in av.keys()&bv.keys():
  x,y=av[t],bv[t];assert all(x[f]==y[f] for f in ['index','stage','language','book'])
  if x['text_kind']==y['text_kind']:assert x['source_hash']==y['source_hash'],'paired source'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'wrong null machine'
  c[2*bool(x[ep])+bool(y[ep])]+=1
 return dict(n=sum(c),cells=c,wins=c[2],losses=c[1],p=tail(c[2],c[1]),p_reverse=tail(c[1],c[2]))
def select(groups,arms):
 return max(arms,key=lambda a:(groups[a]['CMm5'],groups[a]['LATE5'],factors(a)[3]=='F1L',-PRIMARY.index(a)))
def primitives(rs):
 groups={a:dict(n=sum(r['id']==a for r in rs),**{e:sum(r[e] for r in rs if r['id']==a) for e in ['CMm5','LATE5']}) for a in PRIMARY}
 selected=select(groups,SIDE);other=select(groups,[a for a in PRIMARY if a not in SIDE])
 pairs={}
 for a in SIDE:
  b=a.replace('K0Q','K0P')
  pairs[a+':'+b]={e:paired(rs,a,b,e) for e in ['CMm5','LATE5']}
  pairs[a+':'+a+'_NULL']={e:paired(rs,a,a+'_NULL',e) for e in ['CMm5','LATE5']}
 return dict(selected=selected,best_other=other,groups=groups,pairs=pairs,Omega={a:place([r['Omega'] for r in rs if r['id']==a and r['Omega'] is not None],60/132) for a in SIDE})
def decide(z,controls=True,complete=True,powered=True,built=True,require_null=True):
 if not controls:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 if not powered:return 'UNPOWERED'
 if not built:return 'NOT_BUILT'
 a=z['selected'];g=z['groups'];arc=g['I_ARC'];ka=g[a];parent=a.replace('K0Q','K0P');p=z['pairs'][a+':'+parent];pn=z['pairs'][a+':'+a+'_NULL']
 rate=lambda cell,e:g[cell][e]/g[cell]['n']
 nullok=not require_null or (pn['LATE5']['n']>0 and pn['LATE5']['p']<.002)
 if p['LATE5']['p']<.002 and rate(a,'LATE5')>=.5*rate('I_ARC','LATE5') and p['CMm5']['p_reverse']>=.01 and rate(a,'CMm5')>=.5*rate('I_ARC','CMm5') and nullok and z['Omega'][a] is not None and z['Omega'][a]>.02:return 'K0_JOINS'
 below=all(quarter_significant(g[b]['LATE5'],g[b]['n'],arc['LATE5'],arc['n']) for b in SIDE)
 bridge=any(s=='K0Q' and (d==3 or r=='IRREG') and t in ['F1L','FSL'] and rate(b,'LATE5')>=.5*rate('I_ARC','LATE5') for b in PRIMARY for s,d,r,t in [factors(b)])
 if below and bridge:return 'K0_CANNOT'
 if rate(SIDE_SB,'LATE5')>=.5*rate('I_ARC','LATE5') and all(rate(b,'LATE5')<.25*rate('I_ARC','LATE5') for b in SIDE):return 'TEXT_ONLY'
 return 'BRIDGE_MIXED'
def rowcheck(r,stage,plans):
 assert r['stage']==stage and r['trial']>=870000000
 a=r['id'].removesuffix('_NULL');assert a in PRIMARY
 s,d,reader,t=factors(a)
 assert r['text_kind']==t and r['plan_hash']==plans[t],'wrong text'
 assert r['delay']==d and r['reader']==reader and r['support']==s,'delay or machine'
 assert r['closure_status']=='EXACT','capped closure counter'
 assert r['M']==r['merged_windows'];ss=r['component_sizes']
 assert r['R']==sum(ss) and r['J']==len(ss) and r['largest']==max(ss,default=0)
 assert r['class_histogram']==dict(Counter(map(str,ss)))
 bins=[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 assert r['bins']==bins and r['S2']==sum(r['lag'][:32])
 assert r['E8']==(sum(r['lag'][:8])/r['S2'] if r['S2'] else None)
 assert r['gap_counts']==r['gaps64'][:11]
 assert r['Omega']==(sum(r['gap_counts'][1::2])/sum(r['gap_counts']) if sum(r['gap_counts']) else None)
 nf=r['doubles']==0 and 45<=r['S2']<=95 and bins[0]<=6 and bins[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 assert r['MF']==mf and r['CMm']==(nf and mf) and r['CMm5']==(nf and mf and r['largest']<=5)
 assert r['LATE5']==(45<=r['S2']<=95 and bins[0]<=6 and bins[1]>=8 and bins[2]<=24 and bins[3]>=28 and bins[4]<=24)
 assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']])
def validate(rs,counts,stage,plans):
 assert dict(Counter(r['id'] for r in rs))==counts,'counts'
 assert len({(r['trial'],r['id']) for r in rs})==len(rs),'duplicates'
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  rowcheck(r,stage,plans)
  if r['id'].endswith('_NULL'):assert by[r['trial'],r['id'][:-5]]['packet_hash']==r['parent_hash'],'wrong null machine'
 return True
def packetcheck(p,r):
 from law870 import audit
 for f in ['trial','id','stage','source_hash','plan_hash','packet_hash','text_kind','delay','reader','support']:assert p[f]==r[f]
 if p['control']:return
 assert p['key_hash']==digest(p['key']) and p['source_hash']==digest(p['pt'])
 assert p['packet_hash']==digest([p['trial'],p['id'],p['stage'],p['key_hash'],p['source_hash'],p['S']])
 s,d,reader,t=factors(p['id']);assert p['key']['d']==d and p['key']['kind']==('IRREG' if reader=='IRREG' else 'K0'),'delay off by one'
 if s!='I_ARC':audit(p['key'])
 from study870 import FLOOR,independent_closures
 ff=FLOOR.floors(p['S'])
 assert r['closures']==independent_closures(p['S']) and r['closures_m']==ff['closures_m'],'silent capped closure counter'
def finalizer(rs,counts,stage,plans,packets=None,**state):
 try:
  validate(rs,counts,stage,plans)
  if packets is not None:
   by={(r['trial'],r['id']):r for r in rs}
   for p in packets:packetcheck(p,by[p['trial'],p['id']])
  z=primitives(rs);return dict(label=decide(z,**state),primitives=z)
 except (AssertionError,KeyError,ValueError) as e:return dict(label='FAILED_CONTROL',reason=str(e))
def render(z):return canonical(z)+'\n'

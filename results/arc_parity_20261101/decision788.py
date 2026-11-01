"""Frozen whole-row joins, authenticated control state and first-match rules."""
from common788 import *
import numpy as np
from scipy.stats import beta,binom
from functools import lru_cache
PRIMARY=['I_ARC','I_ARC_RB','I_SCAT','I_SB3L','K0_F1L','K0A_F1L','K0_FSL','K0A_FSL']
NULL_PARENTS=['I_ARC_RB','I_SCAT','K0A_F1L','K0A_FSL']
REPORT=['K0A21_F1L','I_S21','I_S7','I_ARC_LF','I_LF','I_ARC_LP','I_LP']
EPS=['CMm5','CMm','CM','CM5F','RUN5','LATE4','LATE5']
LABELS=dict(A=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','NOT_BUILT','K0ARC_CATCHES','K0ARC_CLOSES','K0ARC_BEHIND','K0ARC_MIXED'],B=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','NOT_BUILT','ARC_SPAN','FEW_SITES','SPAN_PART','SPAN_MIXED'],C=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','NOT_BUILT','REBUILD_FAULT','REBUILD_FADES','REBUILD_HOLDS','REBUILD_MIXED'])
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5))if w+l else 1.
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]if n else None
def event(v):
 v=list(v);k=int(sum(v));return dict(k=k,n=len(v),rate=k/len(v)if v else None,exact95=interval(k,len(v)),zero_is_upper_bound=bool(v)and k==0)
def mid(v,t):return(sum(x<t for x in v)+.5*sum(x==t for x in v))/len(v)if v else None
def place(v,t):
 m=mid(v,t);return 2*min(m,1-m)if m is not None else None
def seal(s):
 s=copy.deepcopy(s);s['repair_ledger_hash']=filehash(D/'REPAIRS.json');write(D/'CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(filehash(D/'CONTROL_LEDGER.json')+'\n')
def state():
 assert filehash(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();s=read(D/'CONTROL_LEDGER.json');assert s['repair_ledger_hash']==filehash(D/'REPAIRS.json');return s
def paired(rows,a,b,e,lang='all'):
 aa={r['trial']:r for r in rows if r['id']==a and(lang=='all'or r['language']==lang)};bb={r['trial']:r for r in rows if r['id']==b and(lang=='all'or r['language']==lang)};c=[0]*4
 for t in sorted(aa.keys()&bb.keys()):
  x,y=aa[t],bb[t];assert all(x[k]==y[k]for k in ['trial','index','book','language','stage']),'pairing across trials/texts'
  if x['text_kind']==y['text_kind']:assert x['source_hash']==y['source_hash'],'wrong source join'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'null matched to another machine'
  c[2*bool(x[e])+bool(y[e])]+=1
 return dict(n=sum(c),cells=c,wins=c[2],losses=c[1],p=tail(c[2],c[1]),p_reverse=tail(c[1],c[2]),p_two=min(1.,2*min(tail(c[2],c[1]),tail(c[1],c[2]))),discordant95=interval(c[2],c[1]+c[2]))
def primitive(rows):
 keys=['K0A_F1L','K0A_FSL'];counts={a:sum(r['CMm5']for r in rows if r['id']==a)for a in keys};K=keys[0]if counts[keys[0]]>=counts[keys[1]]else keys[1]
 plain=K.replace('K0A','K0');out=dict(K=K,K_counts=counts,plain=plain,pairs={},placements={})
 pairs=[('I_ARC',b)for b in ['I_ARC_RB','I_SCAT','I_SB3L','K0_F1L','K0_FSL','K0A_F1L','K0A_FSL']]+[('I_ARC_RB',b)for b in ['I_SB3L','K0_F1L','K0_FSL','I_ARC_RB_NULL']]+[('I_SCAT',b)for b in ['I_SB3L','I_SCAT_NULL']]+[(a,b)for a in keys for b in [a.replace('K0A','K0'),a+'_NULL','I_SB3L']]
 for a,b in pairs:out['pairs'][a+':'+b]={e:paired(rows,a,b,e)for e in EPS}
 for a in PRIMARY:
  rr=[r for r in rows if r['id']==a];cc=[r for r in rr if r['CMm5']]
  out['placements'][a]=dict(n=len(rr),corners=len(cc),Omega_all=place([r['Omega']for r in rr if r['Omega']is not None],60/132),Omega_corners=place([r['Omega']for r in cc if r['Omega']is not None],60/132),b_all=place([r['b']for r in rr],110.904))
 return out
def decisions(z,s):
 bad=not s['controls_done']or s['failed_control']or any(s[k]>lim for k,lim in [('logic_repairs',2),('no_value_repairs',4),('formatting_repairs',3)])
 incomplete=not s['complete']or s.get('no_value_fraction',0)>.01 or s.get('source_failure_fraction',0)>.02
 def p(a,b,e='CMm5',two=False):
  if a+':'+b in z['pairs']:return z['pairs'][a+':'+b][e]['p_two'if two else'p']
  return z['pairs'][b+':'+a][e]['p_two'if two else'p_reverse']
 def above(a,b,e='CMm5',cut=.002):return p(a,b,e)<cut
 def omega(a):
  v=z['placements'][a];return v['Omega_all']is not None and v['Omega_all']>.02 and(v['corners']<16 or(v['Omega_corners']is not None and v['Omega_corners']>.02))
 K=z['K'];plain=z['plain'];out={}
 for part in ['A','B','C']:
  if bad:out[part]='FAILED_CONTROL';continue
  if incomplete:out[part]='INCOMPLETE';continue
  if not s['instrument']:out[part]='INSTRUMENT_WEAK';continue
  if not s['power_'+part]:out[part]='UNPOWERED';continue
  if part=='A':
   if not any(s['built'].get(a,False)for a in ['K0A_F1L','K0A_FSL']):out[part]='NOT_BUILT'
   elif above(K,plain)and above(K,K+'_NULL')and above(K,plain,'LATE5')and above(K,'I_SB3L','LATE5')and not above('I_ARC',K,cut=.01)and not above('I_ARC',K,'LATE5',.01)and omega(K)and z['placements'][K]['b_all']>.02:out[part]='K0ARC_CATCHES'
   elif above(K,K+'_NULL')and above(K,'I_SB3L','LATE5')and (lambda q:q['losses']/(q['wins']+q['losses'])if q['wins']+q['losses']else 0)(z['pairs']['I_ARC:'+K]['CMm5'])>=.35:out[part]='K0ARC_CLOSES'
   elif above('I_ARC',K)and above('I_ARC',K,'LATE5'):out[part]='K0ARC_BEHIND'
   else:out[part]='K0ARC_MIXED'
  elif part=='B':
   if not s['built'].get('I_SCAT',False):out[part]='NOT_BUILT'
   elif above('I_ARC','I_SCAT','LATE5')and not above('I_SCAT','I_SB3L','LATE5'):out[part]='ARC_SPAN'
   elif above('I_SCAT','I_SB3L','LATE5')and not above('I_ARC','I_SCAT','LATE5',.01):out[part]='FEW_SITES'
   elif above('I_SCAT','I_SB3L','LATE5')and above('I_ARC','I_SCAT','LATE5'):out[part]='SPAN_PART'
   else:out[part]='SPAN_MIXED'
  else:
   diff=any(p('I_ARC','I_ARC_RB',e,True)<.01 for e in ['CMm5','LATE5'])
   if not s['built'].get('I_ARC_RB',False):out[part]='NOT_BUILT'
   elif diff and s.get('wrong_line_located',False):out[part]='REBUILD_FAULT'
   elif diff:out[part]='REBUILD_FADES'
   elif all(above('I_ARC_RB',b)for b in ['K0_F1L','K0_FSL','I_ARC_RB_NULL'])and above('I_ARC_RB','I_SB3L','LATE5')and omega('I_ARC_RB'):out[part]='REBUILD_HOLDS'
   else:out[part]='REBUILD_MIXED'
 return out
def validate(rows,counts,stage,plans=None,balanced=True):
 assert dict(Counter(r['id']for r in rows))==counts,'row counts first'
 assert len({(r['trial'],r['id'])for r in rows})==len(rows),'duplicate row'
 by={(r['trial'],r['id']):r for r in rows}
 for r in rows:
  assert r['stage']==stage,'pilot pooled into main'
  if stage!='fixture':assert r['trial']>=788000000,'787 rows pooled into main'
  assert r['M']==r['merged_windows'],'legacy graph rank read as M'
  assert r['n5']==r['component_sizes'].count(5),'n5 by class size at most five'
  assert r['S2']==sum(r['lag'][:32])and r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]],'raw bins'
  assert r['gates']['S2_band']==(45<=r['S2']<=95),'exclusive S2 band'
  assert r['gap_counts']==r['gaps64'][:11]and r['gaps_total64']==sum(r['gaps64']),'gap off by one'
  assert r['Omega']==sum(r['gap_counts'][1::2])/sum(r['gap_counts']),'Omega odd/even swapped'
  assert r['R']==sum(r['component_sizes'])and r['J']==len(r['component_sizes'])and r['largest']==max(r['component_sizes'],default=0)
  b=r['bins'];nf=r['doubles']==0 and 45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
  mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
  assert r['MF']==mf and r['CMm']==(mf and nf)and r['CMm5']==(mf and nf and r['largest']<=5),'merged card'
  assert r['LATE5']==(45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24),'LATE5 raw bins'
  assert r['LATE4']==(b[3]>=28 and b[2]<=24)
  assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']]),'role seal'
  a=r['id'].removesuffix('_NULL');assert a in PRIMARY+REPORT+['K0_W1','R63_W2']
  if r['id'].endswith('_NULL'):assert by[r['trial'],a]['packet_hash']==r['parent_hash'],'null machine mismatch'
  if stage!='fixture':
   from adapter788 import kind
   assert r['text_kind']==kind(a)and r['settling']==(3 if kind(a)=='SB3L'else 0),'K0 source/BACK error'
   if plans:assert r['plan_hash']==plans[kind(a)],'wrong text plan'
 ts=[{r['trial']for r in rows if r['id']==a}for a in PRIMARY if a in counts]
 if balanced:assert not ts or all(x==ts[0]for x in ts),'dropped trial kept one cell'
 return True
def finalizer(rows,counts,stage,plans=None):validate(rows,counts,stage,plans);return decisions(primitive(rows),state())
def renderer(z,labels):return canonical(dict(labels=labels,primitives=z))+'\n'

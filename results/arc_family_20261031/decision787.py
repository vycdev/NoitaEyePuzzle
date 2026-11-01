"""Step787 frozen validation, exact joins, first-match rules and renderer."""
from common787 import *
from collections import Counter
import numpy as np
from scipy.stats import beta,binom
from functools import lru_cache
PRIMARY=['Q4','Q4_WIDE','I_ARC','I_SB3L','R63_SB3L','K0_F1L','K0_FSL'];NULL_PARENTS=['Q4','Q4_WIDE','I_ARC'];REPORT=['Q4_D0'];EPS=['CMm5','CMm','CM','CM5F','RUN5','LATE4','LATE5']
ALABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','Q4_FADES','Q4_CANDIDATE','Q4_KEEPS','Q4_MIXED']
BLABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','NOT_BUILT','ARC_JOINS','ARC_LATE_ONLY','FRAME_ONLY','ARC_MIXED']
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5))if w+l else 1.
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]if n else None
def event(v):
 v=list(v);k=int(sum(v));return dict(k=k,n=len(v),rate=k/len(v)if v else None,exact95=interval(k,len(v)))
def mid(v,t):return(sum(x<t for x in v)+.5*sum(x==t for x in v))/len(v)if v else None
def place(v,t):
 m=mid(v,t);return 2*min(m,1-m)if m is not None else None
def seal(s):write(D/'CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(filehash(D/'CONTROL_LEDGER.json')+'\n')
def state():
 assert filehash(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
def paired(rows,a,b,e,lang='all'):
 aa={r['trial']:r for r in rows if r['id']==a and(lang=='all'or r['language']==lang)};bb={r['trial']:r for r in rows if r['id']==b and(lang=='all'or r['language']==lang)};c=[0]*4
 for t in sorted(aa.keys()&bb.keys()):
  x,y=aa[t],bb[t];assert all(x[k]==y[k]for k in ['trial','index','book','language','stage']),'pairing across trials'
  if x['text_kind']==y['text_kind']:assert x['source_hash']==y['source_hash'],'wrong source join'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'null matched to another machine'
  c[2*bool(x[e])+bool(y[e])]+=1
 return dict(n=sum(c),cells=c,wins=c[2],losses=c[1],p=tail(c[2],c[1]),p_reverse=tail(c[1],c[2]),discordant95=interval(c[2],c[1]+c[2]))
def decisions(z,s):
 bad=not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3
 # Source and no-value rules stay distinct; 1.5% source rejection is allowed.
 incomplete=not s['complete']or s.get('no_value_fraction',0)>.01 or s.get('source_failure_fraction',0)>.02
 q=z.get('Q4',{});i=z.get('I_ARC',{})
 def above(v,k,p):return v.get(k,1.)<p
 def A():
  if bad:return 'FAILED_CONTROL'
  if incomplete:return 'INCOMPLETE'
  if not s['instrument']:return 'INSTRUMENT_WEAK'
  if not s['power_A']:return 'UNPOWERED'
  if not all(above(q,k,.01)for k in ['K0_F1L','null','late_I']):return 'Q4_FADES'
  if all(above(q,k,.002)for k in ['K0_F1L','K0_FSL','I_SB3L','null'])and q['late_corner_share']>=.25 and q['J_inside']and q['M_inside']and abs(q['corner_E8']-.227)<=.10 and q['Omega_all']>.02 and(q['corners']<16 or q['Omega_corners']>.02):return 'Q4_CANDIDATE'
  if all(above(q,k,.01)for k in ['K0_F1L','K0_FSL','null','late_I'])and q['Omega_all']>.02:return 'Q4_KEEPS'
  return 'Q4_MIXED'
 def B():
  if bad:return 'FAILED_CONTROL'
  if incomplete:return 'INCOMPLETE'
  if not s['instrument']:return 'INSTRUMENT_WEAK'
  if not s['power_B']:return 'UNPOWERED'
  if not s['built'].get('I_ARC',False):return 'NOT_BUILT'
  if all(above(i,k,.002)for k in ['K0_F1L','K0_FSL','null','late_I'])and i['Omega_all']>.02:return 'ARC_JOINS'
  if above(i,'late_I',.002):return 'ARC_LATE_ONLY'
  if above(q,'late_arc',.002)and not above(i,'late_I',.002):return 'FRAME_ONLY'
  return 'ARC_MIXED'
 return dict(A=A(),B=B())
def primitive(rows):
 z={}
 for a in ['Q4','I_ARC']:
  rr=[r for r in rows if r['id']==a];cc=[r for r in rr if r['CMm5']]
  if not rr:continue
  def inside(k,t):return bool(cc)and np.quantile([r[k]for r in cc],.025)<=t<=np.quantile([r[k]for r in cc],.975)
  z[a]={b:paired(rows,a,b,'CMm5')['p']for b in ['K0_F1L','K0_FSL','I_SB3L']}
  z[a].update(null=paired(rows,a,a+'_NULL','CMm5')['p'],late_I=paired(rows,a,'I_SB3L','LATE5')['p'],late_arc=paired(rows,a,'I_ARC','LATE5')['p'],late_corner_share=sum(r['LATE4']for r in cc)/len(cc)if cc else 0,J_inside=bool(inside('J',111)),M_inside=bool(inside('M',12)),corner_E8=float(np.median([r['E8']for r in cc]))if cc else 999,Omega_all=place([r['Omega']for r in rr if r['Omega']is not None],60/132),Omega_corners=place([r['Omega']for r in cc if r['Omega']is not None],60/132)if cc else None,corners=len(cc))
 return z
def validate(rows,counts,stage,plans=None,balanced=True):
 assert dict(Counter(r['id']for r in rows))==counts,'row counts first'
 assert len({(r['trial'],r['id'])for r in rows})==len(rows),'duplicate row'
 by={(r['trial'],r['id']):r for r in rows}
 for r in rows:
  assert r['stage']==stage,'pilot pooled into main'
  if stage!='fixture':assert r['trial']>=787000000,'historical rows pooled into main'
  assert r['M']==r['merged_windows'],'legacy graph rank read as M'
  assert r['n5']==r['component_sizes'].count(5),'n5 by class size at most five'
  assert r['S2']==sum(r['lag'][:32])and r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]],'raw bins'
  assert r['gates']['S2_band']==(45<=r['S2']<=95),'exclusive S2 band'
  assert r['gap_counts']==r['gaps64'][:11]and r['gaps_total64']==sum(r['gaps64']),'gap off-by-one'
  assert r['Omega']==sum(r['gap_counts'][1::2])/sum(r['gap_counts']),'Omega odd/even swapped'
  assert r['R']==sum(r['component_sizes'])and r['J']==len(r['component_sizes'])and r['largest']==max(r['component_sizes'],default=0)
  b=r['bins'];nf=r['doubles']==0 and 45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
  mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
  assert r['MF']==mf and r['CMm']==(mf and nf)and r['CMm5']==(mf and nf and r['largest']<=5),'merged card'
  assert r['LATE5']==(45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24),'LATE5 event bins'
  assert r['LATE4']==(b[3]>=28 and b[2]<=24)
  assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']]),'role seal'
  a=r['id'].removesuffix('_NULL');assert a in PRIMARY+REPORT+['K0_W1','R63_W2']
  if a.startswith('Q4'):assert r['slip_q']==4,'q other than4'
  if r['id'].endswith('_NULL'):assert by[r['trial'],a]['packet_hash']==r['parent_hash'],'null machine mismatch'
  if stage!='fixture':
   kind='SB3L'if a in PRIMARY[:5]+REPORT else 'F1L'if a=='K0_F1L'else 'FSL'if a=='K0_FSL'else 'W1'if a=='K0_W1'else 'W2'
   assert r['text_kind']==kind and r['settling']==(3 if kind=='SB3L'else 0),'K0 source/BACK error'
   if plans:assert r['plan_hash']==plans[kind],'wrong plan/far sites kept'
 ps=[a for a in PRIMARY if a in counts];ts=[{r['trial']for r in rows if r['id']==a}for a in ps]
 if balanced:assert not ts or all(x==ts[0]for x in ts),'dropped trial kept one cell'
 return True
def finalizer(rows,counts,stage,plans=None,balanced=True):
 validate(rows,counts,stage,plans,balanced);return decisions(primitive(rows),state())
def renderer(z,labels):return canonical(dict(labels=labels,primitives=z))+'\n'

"""One observation, validation, null and final-report path for all stages."""
from common876 import *
from observer876 import metrics
from recount876 import recount_gaps,recount_all
from decoder876 import decode
import numpy as np
from scipy import stats
OPEN=[24,24,24,5,9,5,20,20,20]
GROUPS=[{0,1,2},{4,6,7,8}]
def joint(r):
 g=r['gaps'];return bool(2<=g[0]<=8 and 3<=g[1]<=15 and 18<=g[2]<=34 and 45<=r['S2']<=95 and r['LATE5'])
def supplement(S,r):
 u=UF(1027);protected=[set()for _ in L]
 for i,j,d,s,t in r['windows']:
  for q in range(s,t):u.join(OFF[i]+q,OFF[j]+q+d);protected[i].add(q);protected[j].add(q+d)
 groups=[g for g in u.groups()if len(g)>1];body=lambda p:max(i for i,o in enumerate(OFF)if p>=o)
 used={body(p)for g in groups for p in g};confined=sum(any({body(p)for p in g}<=a for a in GROUPS)for g in groups)
 ew=[];occupancy=[]
 for kind in range(3):
  counts=[[0]*83 for _ in range(2)]
  for i,s in enumerate(S):
   side=0 if i%2==0 else 1
   for t,c in enumerate(s):
    if kind>=1 and t<OPEN[i]:continue
    if kind>=2 and t in protected[i]:continue
    counts[side][c]+=1
  a,b=counts
  ew.append(float(stats.spearmanr(a,b).statistic)if len(set(a))>1 and len(set(b))>1 else None)
  if kind==1:occupancy=[a+b for a,b in zip(a,b)]
 n=sum(occupancy);chi=sum((x-n/83)**2/(n/83)for x in occupancy)
 mask=[a==b for a,b in zip(S[0][:49],S[1][:49])]
 want=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 r.update(E8=sum(r['bins'][:2])/r['S2']if r['S2']else None,Omega=sum(r['gaps'][1::2])/sum(r['gaps'])if sum(r['gaps'])else None,doubles=sum(a==b for s in S for a,b in zip(s,s[1:])),confinement=confined/len(groups)if groups else None,all_confined=bool(groups)and confined==len(groups),unused=[i for i in range(9)if i not in used],W2W3_unused={3,5}.isdisjoint(used),EW=ew,mask49=mask==want,occupancy=occupancy,occupancy_chi=chi,flat_benchmark=bool(min(occupancy)>0 and stats.chi2.sf(chi,82)>=.002))
 r['JOINT51']=joint(r)
 return r
def observe(S):return supplement(S,metrics(S))
def check_packet(p,full=False):
 S=p['S'];r=p['row'];assert list(map(len,S))==L,'length mismatch'
 assert all(0<=c<83 for s in S for c in s),'invalid label'
 if p.get('site_free'):
  assert all(x['origin']in ['synthetic_rng','public_book','structural_null']for x in p['provenance']),'Eye site leaked into SITE_FREE generator'
 assert recount_gaps(S)==r['gaps'],'gap counter mismatch'
 assert r['JOINT51']==joint(r),'JOINT51 mismatch'
 assert r['doubles']==0,'adjacent double'
 assert r['S2']==sum(r['lag'][:32])and r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]],'return bins mismatch'
 if p.get('carries_message'):
  assert [decode(s,k)for s,k in zip(S,p['keys'])]==p['pt'],'separate decoder mismatch'
 if 'parent_S'in p:
  for b,s in enumerate(S):
   parent=p['parent_S'][b]
   assert collections.Counter(s)==collections.Counter(parent),'null histogram mismatch'
   assert all(s[t]==parent[t]for t in p['protected'][b]),'null broke a protected structure'
  assert p['parent_hash']==hashlib.sha256(canon(p['parent_S']).encode()).hexdigest(),'wrong null parent'
 if full:
  z=recount_all(S)
  for k,v in z.items():
   a,b=(sorted(v),sorted(r[k]))if k=='windows'else(v,r[k])
   assert canon(a)==canon(b),(k,a,b)
 return True
def own_null(p):
 S=p['S'];fixed=[set()for _ in S]
 for i,j,d,s,t in p['row']['windows']:
  fixed[i].update(range(s,t));fixed[j].update(range(s+d,t+d))
 for i in range(9):
  end=0
  for j in range(9):
   if j==i:continue
   f=next((t for t,(a,b)in enumerate(zip(S[i],S[j]))if a!=b),min(len(S[i]),len(S[j])))
   end=max(end,min(len(S[i]),f+1))
  fixed[i].update(range(end))
 rng=random.Random(seed('null',p['trial'],p['arm']));out=[];attempts=[]
 for b,s in enumerate(S):
  free=[t for t in range(len(s))if t not in fixed[b]];pool=[s[t]for t in free];attempt=0
  while True:
   attempt+=1;rng.shuffle(pool);v=s[:]
   for t,c in zip(free,pool):v[t]=c
   if all(a!=b for a,b in zip(v,v[1:])):break
  out.append(v);attempts.append(attempt)
 q=dict(trial=p['trial'],index=p['index'],arm=p['arm']+'_NULL',stage=p['stage'],language=p['language'],S=out,site_free=p['site_free'],provenance=p['provenance']+[dict(origin='structural_null',kind='residual_shuffle')],carries_message=False,parent_S=S,protected=[sorted(x)for x in fixed],parent_hash=hashlib.sha256(canon(S).encode()).hexdigest(),null_changed=sum(a!=b for x,y in zip(S,out)for a,b in zip(x,y)),null_free=sum(len(s)-len(f)for s,f in zip(S,fixed)),attempts=attempts)
 q['row']=observe(out);check_packet(q);return q

def tail_event(k,n):
 return dict(k=int(k),n=n,rate=k/n,exact95=[float(stats.beta.ppf(.025,k,n-k+1))if k else 0.,float(stats.beta.ppf(.975,k+1,n-k))if k<n else 1.])
def desc(vals):
 vals=[v for v in vals if v is not None]
 return dict(n=len(vals),mean=float(np.mean(vals)),quantiles=np.quantile(vals,[0,.025,.25,.5,.75,.975,1]).tolist())if vals else dict(n=0,mean=None,quantiles=None)
TARGETS=dict(S2=66,E8=15/66,Omega=60/132,R=363,J=111,M=12,largest=5,closures=69,closures_m=7)
def summarize(rows):
 n=len(rows);out=dict(n=n,scalars={},gaps=[],bins=[],EW=[],events={})
 for k,target in TARGETS.items():
  vals=[r[k]for r in rows if r[k]is not None]
  out['scalars'][k]=desc(vals)
  out['scalars'][k].update(Eye=target,le=tail_event(sum(x<=target for x in vals),len(vals))if vals else None,ge=tail_event(sum(x>=target for x in vals),len(vals))if vals else None)
 for g,target in zip(range(2,13),[5,9,26,11,12,12,11,18,11,10,7]):
  v=[r['gaps'][g-2]for r in rows];out['gaps'].append(dict(gap=g,Eye=target,**desc(v),le=tail_event(sum(x<=target for x in v),n),ge=tail_event(sum(x>=target for x in v),n)))
 for q,target in enumerate([4,11,17,34,17]):
  v=[r['bins'][q]for r in rows];out['bins'].append(dict(bin=q,Eye=target,**desc(v),le=tail_event(sum(x<=target for x in v),n),ge=tail_event(sum(x>=target for x in v),n)))
 for q,target in enumerate([.276,.088,-.025]):
  v=[r['EW'][q]for r in rows if r['EW'][q]is not None];out['EW'].append(dict(trim=q,Eye_rounded_prompt=target,**desc(v),le=tail_event(sum(x<=target for x in v),len(v))if v else None,ge=tail_event(sum(x>=target for x in v),len(v))if v else None))
 for k in ['CMm5','LATE5','JOINT51','all_confined','W2W3_unused','mask49','flat_benchmark']:
  out['events'][k]=tail_event(sum(bool(r[k])for r in rows),n)
 out['events']['no_doubles']=tail_event(sum(r['doubles']==0 for r in rows),n)
 out['events']['gap2_le8']=tail_event(sum(r['gaps'][0]<=8 for r in rows),n)
 out['events']['S2_le40']=tail_event(sum(r['S2']<=40 for r in rows),n)
 out['hist_median']={str(k):float(np.median([r['hist'].get(str(k),r['hist'].get(k,0))for r in rows]))for k in range(2,11)}
 return out
def fisher(a,na,b,nb):return float(stats.fisher_exact([[a,na-a],[b,nb-b]],alternative='greater').pvalue)
def planned_power(pa,pb,tag):
 rng=np.random.default_rng(seed('power',tag));x=rng.binomial(1024,pa,2048);y=rng.binomial(1024,pb,2048)
 hits=sum(fisher(int(a),1024,int(b),1024)<.002 for a,b in zip(x,y));return tail_event(hits,2048)
def reduce_rows(records,screen,stage,reference,n,nn,controls_ok=True,error=None):
 # Same first-match path and renderer are used by fault fixtures and production.
 arms={'A':'QUOTA','B':'TRACKER'};arm=arms[screen];rows=[p['row']for p in records if p['arm']==arm];null=[p['row']for p in records if p['arm']==arm+'_NULL']
 complete=len(rows)==n and len(null)==nn and len({(p['trial'],p['arm'])for p in records})==len(records)
 z=dict(screen=screen,stage=stage,controls_ok=bool(controls_ok),complete=complete,error=error,groups={},comparisons={},pilot_pass=False,weights=dict(Unknown=0,Context=0,**{'Letter-dependent':0}))
 for a,rs in [(arm,rows),(arm+'_NULL',null),('I_ARC_873',reference)]:
  if rs:z['groups'][a]=summarize(rs)
 if not controls_ok:z['label']='FAILED_CONTROL';return z
 if not complete:z['label']='INCOMPLETE';return z
 if stage=='control':z['label']='CONTROL_BASELINE_PASS';return z
 if stage=='pilot':
  event='gap2_le8'if screen=='A'else'S2_le40';a=z['groups'][arm]['events'][event];b=z['groups']['I_ARC_873']['events'][event]
  p=fisher(a['k'],a['n'],b['k'],b['n']);power=planned_power(a['rate'],b['rate'],screen)
  z['comparisons']['pilot']=dict(event=event,p=p,power=power);z['pilot_pass']=p<.002 and power['exact95'][0]>=.80
  z['label']='PILOT_PASS'if z['pilot_pass']else'PILOT_FAIL';return z
 a=z['groups'][arm]['events']['JOINT51'];b=z['groups'][arm+'_NULL']['events']['JOINT51'];ref=z['groups']['I_ARC_873']['events']['JOINT51'];p=fisher(a['k'],a['n'],b['k'],b['n'])
 eligible=bool(a['rate']>=.05 and a['rate']>=10*ref['rate']and p<.002)
 z['comparisons']['JOINT51']=dict(p_vs_own_null=p,rate_ratio_I_ARC=a['rate']/ref['rate']if ref['rate']else None,I_ARC_zero=ref['k']==0,site_free=True)
 if eligible:z['weights']=dict(Unknown=2,Context=-1,**{'Letter-dependent':-1})
 z['label']='SITE_FREE_JOINT51_CANDIDATE'if eligible else'NOTHING_FOR_JOINT51'
 return z
def render(z):
 lines=['Verdict: '+z['label'], '', '|Arm|n|gap2<=5|gap4>=26|S2>=66|LATE5|JOINT51|','|---|---:|---:|---:|---:|---:|---:|']
 for a,g in z['groups'].items():
  vals=[g['gaps'][0]['le'],g['gaps'][2]['ge'],g['scalars']['S2']['ge'],g['events']['LATE5'],g['events']['JOINT51']]
  lines.append('|'+a+'|'+str(g['n'])+'|'+'|'.join(f"{v['k']}/{v['n']}"for v in vals)+'|')
 if z['error']:lines+=['','Rejected by actual validation: '+str(z['error'])]
 return '\n'.join(lines)+'\n'
def finalize(records,screen,stage,reference,n,nn,full=False):
 error=None
 try:
  for p in records:check_packet(p,full=full)
 except(AssertionError,ValueError,KeyError)as e:error=str(e)
 z=reduce_rows(records,screen,stage,reference,n,nn,controls_ok=error is None,error=error)
 return z,render(z)

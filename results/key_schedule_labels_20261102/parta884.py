from common884 import *
from machine884 import *
from native884 import encode,ints
from observe884 import observe,closures,RC,tiecounts
from scipy.stats import binom,beta,fisher_exact
from functools import lru_cache
PH=relocated('physical884',ROOT/'results/arc_solver_ladder_20261102/physical867.py')
@lru_cache(None)
def belowhalf(k,n,j,m):
 # Conservative exact two-sample CP separation, not treating REF as fixed.
 def separated(alpha):
  u=float(beta.ppf(1-alpha/2,k+1,n-k))if k<n else 1.
  l=float(beta.ppf(alpha/2,j,m-j+1))if j else 0.
  return u<.5*l
 if not separated(.999999):return 1.
 lo,hi=1e-12,.999999
 for _ in range(36):
  mid=(lo+hi)/2
  if separated(mid):hi=mid
  else:lo=mid
 return hi
@lru_cache(None)
def signp(w,l):return float(binom.sf(w-1,w+l,.5))if w+l else 1.
def prices(arm,A):
 c=H**A if arm=='REF'else H**int(arm[2:])if arm.startswith('CL')else H if arm=='CONJ'else 13032 if arm=='WALK'else read(D/'WORDLIST.json')['n']if arm=='KEYW'else 2**32
 return dict(parameter_count=str(c),bits=math.log2(c),labels=math.lgamma(84)/math.log(2),bank=math.log2(83*math.comb(83-A,A)/(83-A)),origin=math.log2(A))
def packet(s,arm,stage):
 trial=s['trial'];base_seed=884000000000+trial;row_seed=int(digest([884,'rows',stage,trial,arm])[:16],16)
 k=schedule(arm,basekey(base_seed,s['A']),row_seed);ct=encode(k,s['pt']);r=observe(ct)
 p=dict(id=arm+'_'+s['kind'],arm=arm,stage=stage,trial=trial,index=s['index'],language=s['language'],book=s['book'],kind=s['kind'],source_hash=s['source_hash'],key=k,base_seed=base_seed,row_seed=row_seed,pt=s['pt'],S=ct,row=r,control=False,price=prices(arm,s['A']))
 if arm=='CL1':p.update(period=period(k),ties=tiecounts(ct))
 p['packet_hash']=digest([trial,p['id'],digest(k),s['source_hash'],ct]);return p
NULL=C.CDLL(str(G/'core759.dylib'));NULL.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
def ownnull(p):
 mask=[0]*1027;fixed=[0]*1027;openings=[24,24,24,5,9,5,20,20,20]
 for i,o in enumerate(OFF):
  for t in range(openings[i]+1):fixed[o+t]=1
 for i,j,d,s,t in p['row']['windows']:
  for u in range(s,t):mask[OFF[i]+u]=1;mask[OFF[j]+u+d]=1
 seed=int(digest([759000000,'null',p['trial'],p['id']])[:16],16);out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)()
 rc=NULL.null759(ints(sum(p['S'],[])),ints(mask),ints(fixed),ints(OFF),ints(L),seed,out,perm,info);assert rc==0
 flat=list(out);ct=[flat[o:o+n]for o,n in zip(OFF,L)];P=list(perm)
 for i,(a,b)in enumerate(zip(p['S'],ct)):
  assert collections.Counter(a)==collections.Counter(b)
  for t in range(len(a)):
   if fixed[OFF[i]+t]:assert a[t]==b[t]
   if mask[OFF[i]+t]:assert b[t]==P[a[t]]
 return dict(id=p['id']+'_NULL',arm=p['arm'],trial=p['trial'],stage=p['stage'],index=p['index'],language=p['language'],book=p['book'],kind=p['kind'],source_hash=p['source_hash'],S=ct,row=observe(ct),control=True,parent_hash=p['packet_hash'],null_seed=seed,P=P,null_info=list(info),protected=mask,fixed=fixed)
def validate(p):
 assert list(map(len,p['S']))==L,'truncated body'
 r=p['row'];assert r['doubles']==0,'doubles'
 assert r['closures']==closures(r['windows']),'capped closure counter'
 if p['control']:return
 k=p['key'];PH.legal(k);assert not k['sampler_reads_text'],'sampler reads text'
 expected=schedule(p['arm'],basekey(p['base_seed'],k['A']),p['row_seed'])
 assert k==expected,'sampler differs from frozen text-independent schedule'
 assert p['price']==prices(p['arm'],k['A']),'price omitted parameter'
 assert decode(p['S'],k,p.get('shift_error',0))==p['pt'],'decoder index/naming mismatch'
 if p.get('below_half_call'):assert p.get('reference_treatment')=='two_sample','shared reference treated as fixed'
def flatrow(p):
 z={k:p[k]for k in ('id','arm','trial','index','language','book','kind','source_hash','control')};z.update(p['row']);z.pop('windows',None)
 if not p['control']:z.update(distinct_rows=p['key']['distinct_rows'],parameter_bits=p['price']['bits'])
 if p['arm']=='CL1'and not p['control']:z.update(period=p['period'],ties=p['ties'])
 return z
def summarize(rs):
 import numpy as np
 out={}
 for name in sorted(set(r['id']for r in rs)):
  for lang in ('all','en','fi'):
   rr=[r for r in rs if r['id']==name and(lang=='all'or r['language']==lang)]
   if not rr:continue
   nums=['R','J','M','largest','S2','E8','Omega','passages','closures','closures_m','noncommuting','triangle']
   out[name+'/'+lang]=dict(n=len(rr),events={e:sum(bool(r[e])for r in rr)for e in ('LATE5','CMm5','CMm','JOINT51')},median={k:float(np.median([r[k]for r in rr if r[k]is not None]))for k in nums},mean={k:float(np.mean([r[k]for r in rr if r[k]is not None]))for k in nums},bins=[float(np.mean([r['bins'][j]for r in rr]))for j in range(5)],gaps=[float(np.mean([r['gaps'][j]for r in rr]))for j in range(11)],first_fail=dict(collections.Counter(r['first_fail']for r in rr)),distinct_rows=dict(collections.Counter(r.get('distinct_rows')for r in rr)))
 return out
def primitives(rs):
 g=summarize(rs);pairs={};bounds={}
 for arm in ARMS[1:]:
  for text in TEXTS:
   a=arm+'_'+text;parent={r['trial']:r for r in rs if r['id']==a};nulls={r['trial']:r for r in rs if r['id']==a+'_NULL'}
   ix=parent.keys()&nulls.keys();w=sum(parent[t]['LATE5']and not nulls[t]['LATE5']for t in ix);l=sum(nulls[t]['LATE5']and not parent[t]['LATE5']for t in ix)
   pairs[a]=dict(n=len(ix),wins=w,losses=l,p=signp(w,l))
   if a+'/all'in g and'REF_'+text+'/all'in g:
    aa=g[a+'/all'];rr=g['REF_'+text+'/all'];bounds[a]=dict(p=belowhalf(aa['events']['LATE5'],aa['n'],rr['events']['LATE5'],rr['n']),reference='two_sample')
 return dict(groups=g,pairs=pairs,bounds=bounds)
def decide(z,controls=True,complete=True,powered=True):
 if not controls:return'FAILED_CONTROL'
 if not complete:return'INCOMPLETE'
 if not powered:return'UNPOWERED'
 g=z['groups']
 def holds(a):
  for text in TEXTS:
   key=a+'_'+text;ar=g.get(key+'/all');rr=g.get('REF_'+text+'/all')
   if not ar or not rr:continue
   if all(ar['events'][e]/ar['n']>=.5*rr['events'][e]/rr['n']for e in ('LATE5','CMm5'))and z['pairs'].get(key,{}).get('p',1)<.002 and abs(ar['median']['R']/rr['median']['R']-1)<=.1:return True
  return False
 if holds('CL1'):return'ONE_ROW_HOLDS'
 if any(holds(a)for a in ('CONJ','WALK','KEYW')):return'RECIPE_HOLDS'
 if any(holds(a)for a in ('CL3','CL9')):return'CLASSES_HOLD'
 if all(z['bounds'].get(a+'_'+t,{}).get('p',1)<.002 for a in ('CL1','CL3','CL9','CONJ','WALK','KEYW')for t in TEXTS):return'ROWS_NEEDED'
 return'SCHEDULE_MIXED'
def finalize(ps,**flags):
 error=None
 try:
  for p in ps:validate(p)
 except(AssertionError,ValueError,KeyError)as e:error=str(e)
 z=primitives([flatrow(p)for p in ps]);z['error']=error;z['label']=decide(z,controls=error is None,**flags)
 claimed=next((p['claimed_label']for p in ps if'claimed_label'in p),None)
 if claimed and claimed!=z['label']:z.update(error='claimed label includes forbidden control or wrong branch',label='FAILED_CONTROL')
 return z

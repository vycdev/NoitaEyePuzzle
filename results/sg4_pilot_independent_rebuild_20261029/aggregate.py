import collections,hashlib,json,math,statistics,sys
from pathlib import Path
from rebuild import TH
SC={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293}
MR={'F_early':.06060606060606061,'F_late':.5151515151515151,'log_rate_slope':.010473108393564188,'R_early_over_R_flat':.4958886780518659}
def sign(ds):
 a=[x for x in ds if x is not None];p=sum(x>1e-12 for x in a);m=sum(x< -1e-12 for x in a);n=p+m;return dict(positive=p,negative=m,ties=len(a)-n,missing=len(ds)-len(a),mean_difference=statistics.mean(a) if a else None,p=sum(math.comb(n,k) for k in range(p,n+1))/2**n,attainable_floor=2**-n)
def dist(a,ref):
 a=sorted(x for x in a if x is not None and not math.isnan(x));n=len(a)
 if not n:return dict(n=0,inside=False)
 lo,hi=a[math.ceil(.025*n)-1],a[math.ceil(.975*n)-1]
 return dict(n=n,median=statistics.median(a),lower_middle=a[(n-1)//2],central95=[lo,hi],inside=lo<=ref<=hi,infinite=sum(math.isinf(x) for x in a))
def cell(a):
 n=len(a);need=math.ceil(n/10);floors={}
 for k,t in TH.items():
  yes=unknown=0
  for r in a:
   hit=r[k]>=t and (k!='triangle_agreements' or r['triangle_failures']==0)
   # UNKNOWN may establish a lower bound but this protocol gives it no hit.
   if k=='closures' and r['closure_status']=='UNKNOWN':unknown+=1;hit=False
   yes+=hit
  floors[k]=dict(hits=yes,unknown=unknown,required=need,pass_floor=yes>=need)
 sc={k:dist([r[k] for r in a],v) for k,v in SC.items()};s2=dist([r['S2'] for r in a],66);e8=dist([r['E8'] for r in a],.227);old=dist([r['E8'] for r in a],15/66);c6=dist([r['C6'] for r in a],32.5091324);m={k:dist([r[k] for r in a],v) for k,v in MR.items()}
 doubles=sum(r['doubles'] for r in a);base=all(z['inside'] for z in sc.values()) and all(z['pass_floor'] for z in floors.values()) and doubles==0 and s2['inside'];onset=sum(r['b']>=110.904 and r['S2']<=66 and r['C6']>=32.5091324 and r['S2']>0 and sum(r['counts'][:2])*1000<=227*r['S2'] for r in a)
 return dict(n=n,scalars=sc,S2=s2,E8=e8,E8_historical=old,C6=c6,marginals=m,floors=floors,doubles=doubles,onset=onset,card_v3=base and old['inside'],cohort_v5=base and e8['inside'] and all(z['inside'] for z in m.values()),pooled_counts=[sum(r['counts'][i] for r in a) for i in range(5)],pooled_opportunities=[sum(r['opportunities'][i] for r in a) for i in range(5)],closure_status=dict(collections.Counter(r['closure_status'] for r in a)))
def aggregate(rows, n=48):
 assert len(rows)==2*n
 by={(r['id'],r['trial']):r for r in rows};assert len(by)==2*n
 ids=sorted(t for a,t in by if a=='SG4');assert len(ids)==n and all(('TB3',t) in by for t in ids)
 assert all(by['SG4',t]['language']==by['TB3',t]['language'] for t in ids)
 assert collections.Counter(by['SG4',t]['language'] for t in ids)=={'en':n//2,'fi':n//2}
 arms={}
 for arm in ('SG4','TB3'):
  rr=[by[arm,t] for t in ids];arms[arm]=cell(rr);arms[arm]['per_language']={l:cell([r for r in rr if r['language']==l]) for l in ('en','fi')}
 d=[by['TB3',t]['E8']-by['SG4',t]['E8'] if None not in (by['TB3',t]['E8'],by['SG4',t]['E8']) else None for t in ids];test=sign(d);sg=arms['SG4'];criteria={**{'floor '+k:v['pass_floor'] for k,v in sg['floors'].items()},'zero doubles':sg['doubles']==0,'S2 contains 66':sg['S2']['inside'],'b median':sg['scalars']['b']['lower_middle']>=110.904,'mean E8 decrease':test['mean_difference'] is not None and test['mean_difference']>0,'sign p':test['p']<.01};var={k:statistics.variance([by['SG4',t][k]-by['TB3',t][k] for t in ids]) for k in ('E8','S2')};return dict(arms=arms,paired=test,criteria=criteria,pass_binding=all(criteria.values()),variance=var)
def read_rows(path):
 a=[json.loads(s) for s in Path(path).read_text().splitlines()];assert len(a)==96
 for r in a:
  assert r['physical_ok'] and len(r['lag_counts'])==len(r['lag_opportunities'])==64 and len(r['pairs'])==36
  assert r['S2']==sum(r['lag_counts'][:32]);assert r['counts']==[sum(r['lag_counts'][i:j]) for i,j in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert all(0<=x<=y for x,y in zip(r['lag_counts'],r['lag_opportunities']))
  assert r['closure_status'] in ('EXACT','AT_LEAST','UNKNOWN')
 return a
if __name__=='__main__':
 rows=read_rows(sys.argv[1]);print(json.dumps(aggregate(rows),indent=2,allow_nan=True))

import itertools,json,math,random,time,hashlib
from functools import lru_cache
from pathlib import Path
SEED=2026100531

def ceilmom(I,M):
 if not I:return 0
 d=I+2*M;return (I*I+d-1)//d

def residue(times,L):return {x:{t%L for t in ts} for x,ts in times.items()}
def overlap(S,x,y,L):
 if L<=1:return 0
 return max(len(S[x]&{(v+d)%L for v in S[y]}) for d in range(1,L))

def build_tables(times,k):
 labels=sorted(times);n=len(labels);heavy=sorted(labels,key=lambda x:(-len(times[x]),x))[:min(k,n)];U=[x for x in labels if x not in heavy];tables={}
 for L in range(1,n+1):
  S=residue(times,L);sizes={x:len(S[x]) for x in labels};M={}
  for i,x in enumerate(labels):
   for y in labels[i+1:]:M[x,y]=overlap(S,x,y,L)
  def ov(x,y,M=M):return M.get((x,y),M.get((y,x),0))
  sU=sorted(sizes[x] for x in U);pairU=sorted((ov(x,y) for i,x in enumerate(U) for y in U[i+1:]),reverse=True)
  F={}
  for mask in range(1<<len(heavy)):
   H=[heavy[i] for i in range(len(heavy)) if mask>>i&1];m=L-len(H)
   if m<0 or m>len(U):F[mask]=None;continue
   IH=sum(sizes[x] for x in H);MHH=sum(ov(x,y) for i,x in enumerate(H) for y in H[i+1:])
   cross=sorted((sum(ov(h,y) for h in H) for y in U),reverse=True)
   pu=IH+sum(sU[:m]);MU=MHH+sum(cross[:m])+sum(pairU[:m*(m-1)//2])
   floor=max(max([sizes[x] for x in H]+[0]),ceilmom(IH,MHH),sU[m-1] if m else 0,ceilmom(pu,MU))
   F[mask]=floor
  tables[L]={'F':F,'S':S,'sizes':sizes,'ov':ov,'heavy':heavy,'U':U,'sU':sU,'pairU':pairU}
 return tables,heavy,U

def old_dp(tables,heavy,U,n):
 k=len(heavy);full=(1<<k)-1;inf=n+1
 dp=[[inf]*(1<<k) for _ in range(n+1)];dp[0][0]=0
 for used in range(n):
  for mask in range(1<<k):
   val=dp[used][mask]
   if val==inf:continue
   avail=full^mask;sub=avail
   while True:
    h=sub.bit_count()
    for L in range(max(1,h),n-used+1):
     f=tables[L]['F'][sub]
     if f is not None:dp[used+L][mask|sub]=min(dp[used+L][mask|sub],val+f)
    if sub==0:break
    sub=(sub-1)&avail
 return dp[n][full]

def min_alloc_baseline(F,r,Hmask,k,L):
 # Minimum sum of per-cycle floors over r cycles allocating H once.
 inf=10**9;dp=[inf]*(1<<k);dp[0]=0
 for _ in range(r):
  ndp=[inf]*(1<<k)
  for mask,val in enumerate(dp):
   if val==inf:continue
   sub=Hmask^mask if mask&~Hmask==0 else 0
   # enumerate all subsets of remaining H
   while True:
    if sub.bit_count()<=L and F[sub] is not None:
     ndp[mask|sub]=min(ndp[mask|sub],val+F[sub])
    if sub==0:break
    sub=(sub-1)&(Hmask^mask)
  dp=ndp
 return dp[Hmask]

def group_cost(table,L,r,Hmask,k):
 heavy=table['heavy'];U=table['U'];F=table['F'];m=r*L-Hmask.bit_count()
 if m<0 or m>len(U):return None
 B=min_alloc_baseline(F,r,Hmask,k,L)
 if B>=10**9:return None
 sizes=table['sizes'];ov=table['ov'];H=[heavy[i] for i in range(k) if Hmask>>i&1]
 IH=sum(sizes[x] for x in H);MHH=sum(ov(x,y) for i,x in enumerate(H) for y in H[i+1:])
 small=table['sU'];cross=sorted((sum(ov(h,y) for h in H) for y in U),reverse=True)
 K=(m//L)*(L*(L-1)//2)+(m%L)*((m%L)-1)//2
 pairvals=table['pairU']
 if K>len(pairvals):return None
 MU=MHH+sum(cross[:m])+sum(pairvals[:K]);IMIN=IH+sum(small[:m])
 moment=max(max([sizes[x] for x in H]+[0]),small[m-1] if m else 0,ceilmom(IMIN,MU))
 return max(B,moment),{'B':B,'moment':moment,'Imin':IMIN,'Mupper':MU,'m':m,'K':K}

def outer_dp(tables,heavy,U,n):
 k=len(heavy);full=(1<<k)-1;inf=10**9
 dp=[[inf]*(1<<k) for _ in range(n+1)];dp[0][0]=0;pre=[]
 for L in range(1,n+1):
  old=dp; nxt=[row.copy() for row in old]; trans=0
  for used in range(n+1):
   for mask in range(1<<k):
    val=old[used][mask]
    if val==inf:continue
    avail=full^mask;Hmask=avail
    while True:
     h=Hmask.bit_count()
     maxr=(n-used)//L
     for r in range(1,maxr+1):
      if r*L<h:continue
      cost=group_cost(tables[L],L,r,Hmask,k)
      if cost is None:continue
      nxt[used+r*L][mask|Hmask]=min(nxt[used+r*L][mask|Hmask],val+cost[0]);trans+=1
     if Hmask==0:break
     Hmask=(Hmask-1)&avail
  dp=nxt;pre.append({'length':L,'transitions':trans})
 return dp[n][full],pre

def exact_cycle(times,labels):
 L=len(labels);best=L
 for tail in itertools.permutations(range(1,L)):
  addr=(0,*tail); req={(t-a)%L for x,a in zip(labels,addr) for t in times[x]}
  best=min(best,len(req))
 return best

def exact_partition(times):
 labels=sorted(times);n=len(labels);C={}
 for mask in range(1,1<<n):
  block=[labels[i] for i in range(n) if mask>>i&1];C[mask]=exact_cycle(times,block)
 dp=[0]+[n+1]*((1<<n)-1)
 for mask in range(1,1<<n):
  bit=mask&-mask;sub=mask
  while sub:
   if sub&bit:dp[mask]=min(dp[mask],C[sub]+dp[mask^sub])
   sub=(sub-1)&mask
 return dp[-1]

def evaluate(times,k):
 n=len(times);t,h,U=build_tables(times,k);old=old_dp(t,h,U,n);new,steps=outer_dp(t,h,U,n);exact=exact_partition(times)
 if not old<=new<=exact:raise AssertionError((old,new,exact))
 return {'old':old,'new':new,'exact':exact,'heavy':h,'steps':steps}

def run():
 rng=random.Random(SEED);cases=[]
 for i in range(36):
  n=2+i%6;times={x:{t for t in range(9) if rng.randrange(3)==0} for x in range(n)}
  v=evaluate(times,2);cases.append({'case':i,'times':{str(x):sorted(y) for x,y in times.items()},**v})
 # Fixed exhaustive menu for strictness; first strict case in lexicographic product order.
 subsets=[set(i for i in range(3) if mask>>i&1) for mask in range(8)];witness=None;tested=0
 for choice in itertools.product(range(8),repeat=4):
  times={x:set(subsets[choice[x]]) for x in range(4)};tab,h,U=build_tables(times,2);old=old_dp(tab,h,U,4);new,steps=outer_dp(tab,h,U,4);tested+=1
  if new>old:
   exact=exact_partition(times)
   if not new<=exact:raise AssertionError(('witness exceeds exact',old,new,exact,times))
   witness={'choice_masks':list(choice),'times':{str(x):sorted(ts) for x,ts in times.items()},'old':old,'new':new,'exact':exact,'designated':h,'outer_length_transition_counts':steps}
   break
 return {'status':'PASS','seed':SEED,'random_cases':cases,'strict_search':{'menu_assignments_checked':tested,'winner':witness,'fixed_menu_size':4096}}
if __name__=='__main__':
 start=time.monotonic();res=run();res['elapsed_seconds']=time.monotonic()-start
 Path(__file__).parent.joinpath('synthetic_result.json').write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':res['status'],'random_cases':len(res['random_cases']),'strict_search_checked':res['strict_search']['menu_assignments_checked'],'winner':res['strict_search']['winner'],'elapsed':res['elapsed_seconds']}))


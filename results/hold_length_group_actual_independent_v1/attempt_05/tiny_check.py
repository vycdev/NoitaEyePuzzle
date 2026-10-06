import json,random,time,hashlib
from pathlib import Path
from independent_full import make_tables,old_partition,grouped_partition

def exact_cycle(times,labels):
 L=len(labels);best=L
 import itertools
 for tail in itertools.permutations(range(1,L)):
  addr=(0,*tail);used={(t-a)%L for x,a in zip(labels,addr) for t in times[x]};best=min(best,len(used))
 return best
def exact_partition(times):
 labels=sorted(times);n=len(labels);cost={}
 for mask in range(1,1<<n):cost[mask]=exact_cycle(times,[labels[i] for i in range(n) if mask>>i&1])
 dp=[0]+[n+1]*((1<<n)-1)
 for mask in range(1,1<<n):
  bit=mask&-mask;sub=mask
  while sub:
   if sub&bit:dp[mask]=min(dp[mask],cost[sub]+dp[mask^sub])
   sub=(sub-1)&mask
 return dp[-1]
def ev(times):
 ind,groups,heavy,light=make_tables(times,2);old=old_partition(ind,len(times),len(heavy));new,path=grouped_partition(groups,len(times),len(heavy));exact=exact_partition(times)
 if not old<=new<=exact:raise AssertionError((old,new,exact,times))
 return old,new,exact,path

def run():
 rng=random.Random(2026100531);rows=[]
 for i in range(36):
  n=2+i%6;times={x:{v for v in range(9) if rng.randrange(3)==0} for x in range(n)}
  old,new,exact,path=ev(times);rows.append({'case':i,'times':{str(x):sorted(y) for x,y in times.items()},'old':old,'new':new,'exact':exact})
 witness={0:set(),1:{1},2:{0},3:{0,2}};w=ev(witness)
 return {'status':'PASS','seed':2026100531,'cases':rows,'strict_witness':{'times':{str(x):sorted(y) for x,y in witness.items()},'old':w[0],'new':w[1],'exact':w[2]},'elapsed_seconds':time.monotonic()-start}
if __name__=='__main__':
 start=time.monotonic();d=run()
 if d['elapsed_seconds']>60:raise TimeoutError('tiny menu cap')
 Path(__file__).parent.joinpath('tiny_result.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':d['status'],'cases':len(d['cases']),'strict':d['strict_witness'],'elapsed':d['elapsed_seconds']}))


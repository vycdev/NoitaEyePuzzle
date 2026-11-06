"""Exact hidden-tick puzzle encoder, inverse, and chronological class census."""
from lt1105_common import *
def member(pair,Rset=(0,),n=83,A=27):
 gaps=[3+int(j in pair) for j in range(A)] if n==83 else [n//A+int(j<n%A) for j in range(A)]
 bank=[sum(gaps[:j]) for j in range(A)]
 return dict(name=f'LT_{pair[0]:02d}_{pair[1]:02d}_R'+''.join(map(str,Rset)),n=n,A=A,bank=bank,R=list(Rset),switch=49 if n==83 else 3,period=0,gap4_indices=list(pair))
@lru_cache(None)
def charts(n,bank,switch,b):
 p=list(range(n))
 if b:
  fixed={(a+switch)%n for a in bank};route=sorted(set(range(n))-fixed,key=lambda x:((x*x+(b+1)*x)%n,x));shift=(7*b+1)%len(route)
  for j,x in enumerate(route):p[x]=route[(j+shift)%len(route)]
 return tuple(p)
def sites(m,b,t,q):
 p=charts(m['n'],tuple(m['bank']),m['switch'],b);return tuple(p[(a+q)%m['n']] if t>=m['switch'] else (a+q)%m['n'] for a in m['bank'])
def encode(m,pt,naming,fixed_tick=False,trace=False):
 out=[];states=[]
 for b,row in enumerate(pt):
  q=0;cy=[];ss=[]
  for t,a in enumerate(row):
   ss.append([b,t,q,q-t]);cy.append(naming[sites(m,b,t,q)[a]]);q+=1+int(not fixed_tick and a in m['R'])
  states.append(ss);out.append(cy)
 return (out,states) if trace else out

def inverse(m,ct,naming,fixed_tick=False):
 pos={y:x for x,y in enumerate(naming)};out=[];schedule=[]
 for b,row in enumerate(ct):
  q=0;pt=[];ss=[]
  for t,y in enumerate(row):
   xx=sites(m,b,t,q)
   if pos[y] not in xx:return None
   a=xx.index(pos[y]);ss.append(q-t);pt.append(a);q+=1+int(not fixed_tick and a in m['R'])
  out.append(pt);schedule.append(ss)
 return dict(text=out,tick_counts=schedule)

def census(m,ct,cap=30,limit=65536,supplied=None,fixed_tick=False,first=False):
 start=time.monotonic();n=m['n'];init={} if supplied is None else {y:x for x,y in enumerate(supplied)};solutions={};nodes=0;status='COMPLETE';allobs=set(sum(ct,[]))
 def search(pos,states):
  nonlocal nodes,status
  if status!='COMPLETE' or (first and solutions):return
  nodes+=1
  if time.monotonic()-start>=cap:status='UNRESOLVED_TIME';return
  # Every body carries its own hidden cumulative tick count.
  states=[list(s) for s in states];front=collections.defaultdict(list)
  for b,(t,q) in enumerate(states):
   while t<len(ct[b]) and ct[b][t] in pos:
    xs=sites(m,b,t,q);x=pos[ct[b][t]]
    if x not in xs:return
    a=xs.index(x);q+=1+int(not fixed_tick and a in m['R']);t+=1
   states[b]=[t,q]
   if t<len(ct[b]):front[ct[b][t]].append((b,t,q))
  if not front:
   sig=[None]*n
   for y,x in pos.items():sig[x]=y
   rest=iter(sorted(set(range(n))-set(pos)))
   for x in range(n):
    if sig[x] is None:sig[x]=next(rest)
   w=inverse(m,ct,sig,fixed_tick);assert w is not None and encode(m,w['text'],sig,fixed_tick)==ct
   key=tuple(map(tuple,w['text']))
   if key not in solutions:
    if len(solutions)>=limit:status='UNRESOLVED_STORAGE';return
    solutions[key]=dict(w,naming=sig)
   return
  used=set(pos.values());opts={}
  for y,fs in front.items():
   d=set(range(n))-used
   for b,t,q in fs:d.intersection_update(sites(m,b,t,q))
   if not d:return
   opts[y]=d
  y=min(opts,key=lambda y:(len(opts[y]),-len(front[y]),y))
  for x in sorted(opts[y]):search(pos|{y:x},states)
 search(init,[[0,0] for _ in ct])
 return dict(status=status,witnesses=sorted(solutions.values(),key=lambda w:(w['text'],w['naming'])),classes=len(solutions),nodes=nodes,seconds=time.monotonic()-start,mode='existence' if first else 'complete_classes',fixed_tick=fixed_tick)

def all_members():return [member(pair,rs) for pair in itertools.combinations(range(27),2) for rs in [(0,),(0,1)]]
if __name__=='__main__':
 clock('catalogue_freeze_before');ms=all_members();assert len(ms)==702
 write(R/'CATALOGUE_FREEZE1105.json',dict(before_any_screen=True,members=ms,count=702,bank_count=351,R_sets=[[0],[0,1]],source_order=ABC,alternative_orders=0,extra_quotient=1,translation_gauge=83,rule='emit then q+=1+[rank in R]; reset per body; t49 late charts exact1094',soundness=pin(R/'SOUNDNESS1105.md'),null_seeds=read(R/'RESERVATIONS1105.json')['seeds']['eye_null'],caps=dict(census_seconds=30,classes=65536,exposed_total_seconds=1200,eye_legality_total_seconds=1800),exposed_source='Previously exposed1094prose; no fresh-gate credit',stage5_price_limit_seconds=2700))
 checkpoint('freeze 702 LETTER_TICK members and exact state-carrying decoder argument')

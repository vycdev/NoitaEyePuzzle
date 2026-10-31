"""Plant-free, exhaustive full-dial cubes; no action list is materialized."""
import itertools,math,random,statistics
from runtime749 import *
def choose():
 rows=read('ORACLE_ROWS.json');candidates=[];order=read('PROTOCOL.json')['oracle_order']
 for dose in order:
  rs=[r for r in rows if r['dose']==dose]
  if len(rs)==2 and all(r.get('first_class') is not None for r in rs):candidates.append((rs[0]['unit_count'],statistics.median(r['first_conflicts'] for r in rs),order.index(dose),dose))
 dial=min(candidates)[-1] if candidates else 'readers_only'
 save('CUBE_DIAL.json',dict(dose=dial,rule='Fewest supplied integer units with both successes; then median first conflicts; frozen dose order. Enumerate the full dial without any oracle values.',candidates=candidates));return dial

def injection(pool,k,rank):
 pool=list(pool);out=[]
 for j in range(k):
  block=math.perm(len(pool)-1,k-j-1);i,rank=divmod(rank,block);out.append(pool.pop(i))
 assert rank==0;return out

def dimensions(packet,dose):
 n=packet['params']['n'];a=packet['params']['a'];L=sum(packet['params']['lengths']);actions={'one_action':1,'two_actions':2,'three_actions':3,'all_actions_readers':a}.get(dose,0)
 if actions:
  total=math.factorial(n)**actions
  if dose=='all_actions_readers':total*=math.perm(n-1,a-1)
  return dict(kind='actions',actions=actions,total=total)
 if dose=='readers_only':return dict(kind='readers',total=math.perm(n-1,a-1))
 slots=[(b,t) for b,length in enumerate(packet['params']['lengths']) for t in range(length)]
 if dose=='plaintext_30pct':slots=slots[:int(.3*L)]
 else:
  p=packet['params'];opens=[max(p['prefix'][sum(8-k for k in range(min(b,j)))+abs(j-b)-1] for j in range(9) if b!=j) for b in range(9)];slots=[(b,t) for b,length in enumerate(p['lengths']) for t in range(opens[b])]
 slots=[(b,t) for b,t in slots if t!=0] # every shared reset root is canonically0
 return dict(kind='plaintext',slots=slots,total=a**len(slots))

def assignments(packet,dose,rank):
 n=packet['params']['n'];a=packet['params']['a'];d=dimensions(packet,dose);assert 0<=rank<d['total'];out=[]
 if d['kind']=='actions':
  if dose=='all_actions_readers':
   rank,r=divmod(rank,math.perm(n-1,a-1));out.extend((f'R{j+1}',v) for j,v in enumerate(injection(range(1,n),a-1,r)))
  fact=math.factorial(n);rs=[]
  for j in range(d['actions']):rank,r=divmod(rank,fact);rs.append(r)
  for j,r in enumerate(reversed(rs)):out.extend((f'U{j}_{x}',v) for x,v in enumerate(injection(range(n),n,r)))
 elif d['kind']=='readers':out.extend((f'R{j+1}',v) for j,v in enumerate(injection(range(1,n),a-1,rank)))
 else:
  values=[]
  for _ in d['slots']:rank,v=divmod(rank,a);values.append(v)
  out.extend((f'p{b}_{t}',v) for (b,t),v in zip(d['slots'],reversed(values)))
 return out

class CubePlan:
 def __init__(self,packet,dose,sample):
  self.packet=packet;self.dose=dose;self.total=dimensions(packet,dose)['total'];rg=random.Random(753300004);self.first=[];seen=set()
  while len(self.first)<min(32,self.total):
   r=rg.randrange(self.total)
   if r not in seen:self.first.append(r);seen.add(r)
  self.excluded=sorted(seen);self.count=len(self.first) if sample else self.total
 def __getitem__(self,index):
  assert 0<=index<self.count
  if index<len(self.first):rank=self.first[index]
  else:
   rank=index-len(self.first)
   for r in self.excluded:
    if r<=rank:rank+=1
    else:break
  return dict(rank=rank,assign=assignments(self.packet,self.dose,rank))

def plan(packet,sample=False):
 dose=read('CUBE_DIAL.json')['dose'];cubes=CubePlan(packet,dose,sample);return cubes,cubes.total

def controls():
 rows=[]
 packet=dict(params=dict(n=5,a=3,lengths=[13]*9,prefix=[1]*36))
 for dose in ['one_action','two_actions','three_actions','all_actions_readers','readers_only','plaintext_30pct','opening_plaintext']:
  d=dimensions(packet,dose);p=CubePlan(packet,dose,True);assert p.count==min(32,d['total']);assert len({p[i]['rank'] for i in range(p.count)})==p.count
  for i in range(p.count):
   units=dict(p[i]['assign'])
   for j in range({'one_action':1,'two_actions':2,'three_actions':3,'all_actions_readers':3}.get(dose,0)):assert sorted(units[f'U{j}_{x}'] for x in range(5))==list(range(5))
  rows.append(dict(dose=dose,total=d['total'],sample=p.count))
 # Exhaustive actual rank-to-permutation bijection and reader injection.
 assert {tuple(v for k,v in assignments(packet,'one_action',r)) for r in range(math.factorial(5))}==set(itertools.permutations(range(5)))
 assert {tuple(v for k,v in assignments(packet,'readers_only',r)) for r in range(math.perm(4,2))}==set(itertools.permutations(range(1,5),2))
 save('CUBE_CONTROLS.json',dict(status='PASS',rows=rows,full_dial=True,not_materialized=True))

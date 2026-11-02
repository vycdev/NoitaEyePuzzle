"""Text-independent row recipes; physical independent-set machine."""
from common884 import *
ARMS=['REF','CL9','CL3','CL1','CONJ','WALK','KEYW','SEED'];TEXTS=['SB3L','FSL']
H=math.comb(14,6)*15*math.comb(13,6)*15
def basekey(seed,A=27,N=83):
 r=random.Random(seed);cuts=[0]+sorted(r.sample(range(1,N-A),A-1))+[N-A]
 bank=[r.randrange(N)]
 for j in range(A-1):bank.append((bank[-1]+cuts[j+1]-cuts[j]+1)%N)
 deck=list(range(N));r.shuffle(deck)
 return dict(N=N,A=A,read=bank,D=deck,X=sorted(bank)[:min(14,A)],Y=[p for p in range(N)if p not in bank][:min(13,N-A)])
def uniform(r,pools):
 out=[]
 for pool in pools:
  v=r.sample(pool,6);out.extend([v[j:j+2]for j in (0,2,4)])
 return out
def signature(row):return tuple(sorted(tuple(sorted(p))for p in row))
class Mulberry32:
 def __init__(self,s):self.s=s
 def next(self):
  self.s=(self.s+0x6D2B79F5)&0xffffffff;t=((self.s^(self.s>>15))*(self.s|1))&0xffffffff
  t^=(t+((t^(t>>7))*(t|61)))&0xffffffff
  return(t^(t>>14))&0xffffffff
 def below(self,n):
  lim=2**32-2**32%n
  while True:
   z=self.next()
   if z<lim:return z%n
 def perm(self,v):
  v=list(v)
  for j in range(len(v)-1,0,-1):
   k=self.below(j+1);v[j],v[k]=v[k],v[j]
  return v
def schedule(arm,k,seed,parameter=None):
 # This interface deliberately has no source or plaintext argument.
 r=random.Random(seed);pools=[k['X'],k['Y']];A=k['A'];rows=[]
 if arm=='REF':rows=[uniform(r,pools)for _ in range(A)];param=None
 elif arm.startswith('CL'):
  m=int(arm[2:]);bases=[uniform(r,pools)for _ in range(m)];rows=[bases[a%m]for a in range(A)];param=bases
 elif arm=='CONJ':
  b=uniform(r,pools)if parameter is None else parameter;param=b
  for a in range(A):
   rows.append([[pool[(pool.index(x)+a)%len(pool)],pool[(pool.index(y)+a)%len(pool)]]for pool,ps in zip(pools,[b[:3],b[3:]])for x,y in ps])
 elif arm=='WALK':
  if parameter is None:
   u=[r.choice([i for i in range(1,len(p))if math.gcd(i,len(p))==1])for p in pools]
   ix=r.randrange(len(pools[0])*len(pools[1])-1)+1;v=[ix//len(pools[1]),ix%len(pools[1])];param=u+v
  else:param=parameter;u=param[:2];v=param[2:]
  for a in range(A):
   row=[]
   for p,uu,vv in zip(pools,u,v):
    q=[p[(a*vv+j*uu)%len(p)]for j in range(6)];row.extend(q[j:j+2]for j in (0,2,4))
   rows.append(row)
 elif arm=='KEYW':
  words=read(G/'words.json');word=r.choice(words)if parameter is None else parameter;param=word
  orders=[sorted(p,key=lambda x:digest([884,'KEYW',word,side,p.index(x)]))for side,p in zip(['X','Y'],pools)]
  for a in range(A):rows.append([q[j:j+2]for p in orders for q in [[p[(a+j)%len(p)]for j in range(6)]]for j in (0,2,4)])
 elif arm=='SEED':
  param=r.getrandbits(32)if parameter is None else parameter;g=Mulberry32(param)
  for a in range(A):rows.append([q[j:j+2]for p in pools for q in [g.perm(p)[:6]]for j in (0,2,4)])
 else:raise ValueError(arm)
 z=copy.deepcopy(k);z.update(swaps=rows,arm=arm,parameter=param,sampler_seed=seed,sampler_reads_text=False,naming='rotating',distinct_rows=len(set(map(signature,rows))))
 return z
def maps(k):
 rows=[]
 for pairs in k['swaps']:
  row=list(range(k['N']))
  for x,y in pairs:row[x],row[y]=row[y],row[x]
  rows.append(row)
 return rows
def decode(ct,k,shift_error=0):
 # Independent inverse: card-label dictionary, no encoder's positions/state/U.
 answers=[];n=k['N'];bank={s:i for i,s in enumerate(k['read'])}
 for body in ct:
  d=dict(enumerate(k['D']));history=[]
  for face in body:
   positions={c:s for s,c in d.items()};site=positions[face]
   if site not in bank:raise ValueError('face outside bank')
   a=(bank[site]-sum(x+1 for x in history[-3:])+shift_error)%k['A'];history.append(a)
   d={i:d[(i+1)%n]for i in range(n)}
   if len(history)>3:
    for x,y in k['swaps'][history[-4]]:d[x],d[y]=d[y],d[x]
  answers.append(history)
 return answers
def period(k):
 row=maps(k)[0];f=[row[(p-1)%k['N']]for p in range(k['N'])];seen=set();order=1;cycles=[]
 for p in range(k['N']):
  if p in seen:continue
  q=p;c=0
  while q not in seen:seen.add(q);c+=1;q=f[q]
  cycles.append(c);order=math.lcm(order,c)
 return dict(order=order,cycles=cycles)

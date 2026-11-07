"""Independent literal chronological checker from frozen public transition tables."""
from m102_1181_common import *

def physical(name,key,pt,commuting=False):
 assert sorted(key['sigma'])==list(range(83));port=1 if name=='ROOKPORT1' else 2 if name=='RUNOPORT2' else None
 if not port:
  data=read(G/'pinned/finite_tables.json')[name];T,N=data['emit'],data['next']
 if port and not commuting:assert len(key['charts'])==9 and all(sorted(C)==list(range(83)) for C in key['charts'])
 if port and 'banks' in key:assert all(len(T)==27 and len(set(T))==27 and all(0<=x<83 for x in T) for T in key['banks'].values())
 rows=[]
 for b,row in enumerate(pt):
  state=0;context=();out=[]
  for t,a in enumerate(row):
   assert 0<=a<27
   if t in (0,28,36,[54,57,60,50,52,54,56,58,60][b]):state=0;context=()
   if port:
    k=','.join(str(x) for x in context)
    if 'banks' in key:values=key['banks'][k]
    else:
     h=hashlib.sha256((str(key['bank_seed'])+':'+k).encode()).digest();rng=random.Random(int.from_bytes(h,'big'));values=rng.sample(list(range(83)),27)
    x=values[a];context=tuple((*context,x)[-port:])
   else:x=T[state][a];state=N[state][a]
   if t>=49:
    if commuting:x=(x+7*b)%83
    elif port:x=key['charts'][b][x]
    elif b:
     exponent=next(e for e in range(2*b+1,332) if math.gcd(e,82)==1);x=(pow((x+3*b)%83,exponent,83)+b*b)%83
   out.append(key['sigma'][x])
  rows.append(out)
 return rows

def pin_tables():
 from m102_1181_models import FINITE,table
 obj={name:dict(emit=table(name)[0],next=table(name)[1]) for name in FINITE};write(G/'pinned/finite_tables.json',obj);write(R/'TRANSITION_TABLES1181.json',dict(pin=pin(G/'pinned/finite_tables.json'),public_finite_models=sorted(FINITE),scope='Public emitted-coordinate/next-state definitions, not planted keys or Eye data. Replay reads only these frozen literal tables and independently applies clock, charts and naming.'))
if __name__=='__main__':pin_tables()

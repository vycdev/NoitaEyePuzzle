"""Independent card-position implementation of the same frozen specifications."""
from cr1036_models import SPECS
from cr1036_common import *
@functools.lru_cache(maxsize=128)
def geometry(model,n,a,x,k):
 s=SPECS[model];rs=[2*((s['m']*z+k)%a)for z in range(a)];chart=[-1]*n
 for z,v in enumerate(rs):chart[3*z]=v
 remain=iter(v for v in range(n)if v not in rs)
 for p in range(n):
  if chart[p]<0:chart[p]=next(remain)
 bank=[v for v in range(n)if v<2*a and v%2==0];reserve=[v for v in range(n)if v not in bank];moves=[]
 for letter in range(a):
  zz={'NORMAL':letter,'PLUS1':(letter+1)%a,'MINUS1':(letter-1)%a,'REVERSE':(-letter)%a}[s['index']];b=(zz+k)%a;move=list(range(n))
  # Forward card positions compose in the written component order.
  for c in s['order']:
   if c==s['omit']:continue
   back=list(range(n))
   if c=='T':
    if(s['zero_turn']or b!=0)and(s['space_turn']or letter!=a-1):back=[(p-s['turn'])%n for p in range(n)]
   elif b!=0 or not s['guard']:
    route,shift=(bank,(b+x)*s['bank_sign']+s['bank_delta'])if c=='B'else(reserve,(3*b+x)*s['reserve_sign']+s['reserve_delta'])
    for rank,p in enumerate(route):back[p]=route[(rank-shift)%len(route)]
   move=[back[p]for p in move]
  moves.append(tuple(move))
 return rs,chart,moves
# Only function definitions are reused, with this independent geometry binding.
definitions(ROOT/'scripts/cr1033_physical.py',['physical','forced_root','grade'],globals())

def physical_table(model,n=83,a=27):
 data=bytearray()
 for x,k in itertools.product(range(a),repeat=2):
  rs,chart,moves=geometry(model,n,a,x,k);hi=[chart.index(v)for v in range(n)]
  for move in moves:
   inv=[move.index(v)for v in range(n)];data.extend(hi[inv[chart[p]]]for p in range(n))
 p=G/f'tables/PHYSICAL_{model}_N{n}_A{a}.actions';p.write_bytes(data);return p

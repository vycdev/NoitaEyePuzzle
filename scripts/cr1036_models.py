"""Mechanical one-field/one-component neighbourhood of the pinned A4 action."""
from cr1036_common import *
BASE=dict(bank_delta=0,reserve_delta=0,turn=1,bank_sign=1,reserve_sign=1,omit='NONE',order='BRT',index='NORMAL',zero_turn=True,space_turn=True,guard=True,m=1)
def generate():
 rows=[]
 def add(id,group,field,value,rank):
  s=dict(BASE);s[field]=value;rows.append(dict(id=id,group=group,change=dict(field=field,value=value),spec=s,rank=rank))
 for delta in [1,-1,2,-2]:
  for group,field in [('BANK','bank_delta'),('RESERVE','reserve_delta'),('TURN','turn')]:
   add(group+('_PLUS'if delta>0 else'_MINUS')+str(abs(delta)),group,field,1+delta if field=='turn'else delta,0 if abs(delta)==1 else 2)
 for order in ['RBT','BTR']:add('ORDER_'+order,'ORDER','order',order,1)
 for group,field in [('BANK','bank_sign'),('RESERVE','reserve_sign')]:add(group+'_REVERSE',group,field,-1,1)
 add('TURN_REVERSE','TURN','turn',-1,1)
 for mode in ['PLUS1','MINUS1','REVERSE']:add('INDEX_'+mode,'INDEX','index',mode,1)
 add('ZERO_TURN_OFF','ZERO_SPACE','zero_turn',False,3);add('SPACE_TURN_OFF','ZERO_SPACE','space_turn',False,3)
 add('ZERO_SHUFFLE_ON','GUARD','guard',False,3)
 for m in [2,4,5,7,8]:add('READER_M'+str(m),'READER','m',m,4)
 for c in 'BRT':add('OMIT_'+c,'OMISSION','omit',c,5)
 return sorted(rows,key=lambda r:(r['rank'],rows.index(r)))
VARIANTS=generate();SPECS={r['id']:r['spec']for r in VARIANTS};SPECS['A4']=BASE

def readers(a,n):return[3*z for z in range(a)]
def pull(model,n,a,x,k,z):
 s=SPECS[model];bank=list(range(0,2*a,2));rest=[p for p in range(n)if p not in bank];h=[-1]*n
 assert math.gcd(s['m'],a)==1
 for c,p in enumerate(readers(a,n)):h[p]=2*((s['m']*c+k)%a)
 other=iter(p for p in range(n)if p not in h)
 for p in range(n):
  if h[p]<0:h[p]=next(other)
 hi=[0]*n
 for p,v in enumerate(h):hi[v]=p
 z0=z
 if s['index']=='PLUS1':z=(z+1)%a
 elif s['index']=='MINUS1':z=(z-1)%a
 elif s['index']=='REVERSE':z=(-z)%a
 b=(z+k)%a;perm=list(range(n))
 for c in s['order']:
  if c==s['omit']:continue
  op=list(range(n))
  if c in 'BR'and(b or not s['guard']):
   group=bank if c=='B'else rest
   shift=s['bank_sign']*(b+x)+s['bank_delta']if c=='B'else s['reserve_sign']*(3*b+x)+s['reserve_delta']
   for j,p in enumerate(group):op[p]=group[(j+shift)%len(group)]
  elif c=='T'and(s['zero_turn']or b)and(s['space_turn']or z0!=a-1):op=[(p+s['turn'])%n for p in range(n)]
  perm=[perm[op[p]]for p in range(n)]
 out=bytes(hi[perm[h[p]]]for p in range(n));assert sorted(out)==list(range(n));return out

def table(model,n=83,a=27,mutant=None):
 data=bytearray()
 for x,k,z in itertools.product(range(a),repeat=3):
  row=list(pull(model,n,a,x,k,(z+1)%a if mutant=='swapped_letters'else z))
  if mutant=='inverse_pull':row=[row.index(i)for i in range(n)]
  if mutant=='identity_zero'and(z+k)%a==0:row=list(range(n))
  data.extend(row)
 p=tablepath(model,n,a,mutant);p.write_bytes(data);return p

def canonical_table(path,n=83,a=27):
 """Simultaneous site relabelling, preserving each named reader, separately at each root.
 Anchored traversal orders readers first, then action-labelled neighbours. All sites
 must be reachable; no unproved merges of disconnected components are allowed.
 """
 data=Path(path).read_bytes();h=hashlib.sha256();unanchored=0
 for root in range(a*a):
  acts=[data[(root*a+z)*n:(root*a+z+1)*n]for z in range(a)];order=readers(a,n);seen=set(order)
  for p in order:
   for act in acts:
    v=act[p]
    if v not in seen:seen.add(v);order.append(v)
  if len(order)<n:
   unanchored+=1;h.update(b'RAW'+data[root*a*n:(root+1)*a*n]);continue
  ren={v:i for i,v in enumerate(order)};h.update(b'CAN')
  for act in acts:h.update(bytes(ren[act[p]]for p in order))
 return h.hexdigest(),unanchored

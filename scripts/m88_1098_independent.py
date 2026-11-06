"""Independent scalar puzzle decoder, matching counter, and naming oracle."""
from m88_1098_common import *
def physical(m,ct):
 n=m['n'];a=m['A'];name=m['family'];key=m['key'];bank=m['bank'];s=m['switch'];out=[]
 # Independent reconstruction of every full-size keyword bank.
 if n==83:
  if name in ['PULSE4','PHASE7','RATE8','OFFSET4']:gaps=[3+(j in [3,19]) for j in range(27)]
  elif name=='GAP5':gaps=[5 if j==key else 3 for j in range(27)]
  elif name=='GAP26':
   short,long=list(itertools.permutations(range(27),2))[key];gaps=[2 if j==short else 6 if j==long else 3 for j in range(27)]
  else:
   gaps=[2]*7+[3]*11+[4]*9;random.Random(10980017+(key*31 if name=='REED16' else 0)).shuffle(gaps)
  bb=[];acc=0
  for gap in gaps:bb.append(acc);acc+=gap
  assert acc==83
  if name=='ORDER24':
   order=list(itertools.permutations([1,2,3,4]))[key];bb=[bb[0]]+[bb[j] for j in order]+bb[5:]
  assert bb==bank
 def q(b,t):
  z=t
  if t>=s:
   length=t-s+1
   if name=='OFFSET4' and b:z+=(key//2**((b-1)%4))%2
   if name=='RATE8' and b:z+=length*((key//2**(b-1))%2)
   if name=='PULSE4':
    z+=(length//4)*key.bit_count()+sum((key//2**j)%2 for j in range(length%4))
   if name=='PHASE7':z+=(t-s+key)//7
  return z%n
 for b,body in enumerate(ct):
  p=list(range(n));fixed={(x+q(b,s))%n for x in bank};coefficient=b+1+(2*(key+1) if name=='ROUTE16' else 0)
  order=sorted([x for x in range(n) if x not in fixed],key=lambda x:((x*x+coefficient*x)%n,x));shift=7*b+1
  if name=='ROTOR4':shift+=1+(key//2**((b-1)%4))%2 if b else 0
  if name=='OFFSET4':shift+=3
  if name=='OCTAVE24' and b:shift+=1+(key//2**(3*(b-1)))%8
  if b:
   for j,x in enumerate(order):p[x]=order[(j+shift)%len(order)]
  rows=[]
  for t in range(len(body)):
   occupied=[]
   for x in bank:
    physical_site=(x+q(b,t))%n;occupied.append(p[physical_site] if t>=s else physical_site)
   rows.append(occupied)
  out.append(rows)
 return out
def literal_encode(m,pt,sigma):
 table=physical(m,pt)
 return [[sigma[table[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(pt)]
def empty_certificate(m,ct):
 table=physical(m,ct);occ=collections.defaultdict(list)
 for b,row in enumerate(ct):
  for t,y in enumerate(row):occ[y].append((b,t))
 for y,coords in sorted(occ.items()):
  domain=set(range(m['n']));used=[]
  for b,t in coords:
   domain.intersection_update(table[b][t]);used.append(dict(body=b,offset=t,sites=table[b][t]))
   if not domain:return dict(glyph=y,occurrences=used,empty_intersection=True)
 return None
def brute(m,ct):
 table=physical(m,ct);out=set();keys=0
 inv=[[{x:a for a,x in enumerate(row)} for row in body] for body in table]
 for sigma in itertools.permutations(range(m['n'])):
  pos=[0]*m['n']
  for x,y in enumerate(sigma):pos[y]=x
  text=[];legal=True
  for b,body in enumerate(ct):
   decoded=[]
   for t,y in enumerate(body):
    if pos[y] not in inv[b][t]:legal=False;break
    decoded.append(inv[b][t][pos[y]])
   if not legal:break
   text.append(tuple(decoded))
  if legal:keys+=1;out.add(tuple(text))
 return out,keys
defs(ROOT/'scripts/m87_1091_recount.py',{'replay_witness','independent_count'},globals())

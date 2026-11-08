"""Separate scalar physical puzzle replay; no production transition table/code."""
from m103_1187_common import L,ALIGN
from itertools import permutations
from math import gcd
PITS=[(x,y,4-x-y) for x in range(5) for y in range(5-x)]
STRANDS=list(permutations(range(4)));CACHE=list(permutations(range(5),3))

def step(name,state,letter):
 if name in ('SOW15','SOW_RETURN'):
  values=list(PITS[state]);pit=letter%3;number=values[pit];values[pit]=0
  for k in range(1,number+1):values[(pit+(k if name=='SOW15' else -k))%3]+=1
  return PITS.index(tuple(values))
 if name=='INTERLOCK16':
  chosen=letter%4;guard=bool(state&(1<<((chosen+1)%4)));return state^(1<<((chosen+2)%4 if guard else chosen))
 if name=='ROUTE_RELEASE':
  chosen=letter%4;return (state & (15^(1<<((chosen+1)%4))) & (15^(1<<((chosen+3)%4))))|(1<<chosen)
 if name in ('CABLE24','CABLE_TUCK'):
  row=list(STRANDS[state])
  if name=='CABLE_TUCK':row=row[:letter%4]+row[letter%4+1:]+[row[letter%4]]
  elif letter&1:
   j=letter%3;row[j],row[j+1]=row[j+1],row[j]
  else:row=[row[1],row[2],row[3],row[0]]
  return STRANDS.index(tuple(row))
 if name in ('AVALANCHE16','GRAIN_RETURN'):
  h=[(state//(2**j))%2 for j in range(4)];h[letter%4]+=1
  direction=1 if name=='AVALANCHE16' else -1
  for j in (range(4) if direction==1 else range(3,-1,-1)):
   topples=h[j]//2;h[j]%=2;dest=j+direction
   if 0<=dest<4:h[dest]+=topples
  return sum(v*2**j for j,v in enumerate(h))
 if name in ('RECHARGE27','PHEROMONE27','SPELL_SUSTAIN'):
  h=[state%3,state//3%3,state//9%3];j=letter%3
  if name=='SPELL_SUSTAIN':h[(j+2)%3]=max(0,h[(j+2)%3]-1);h[j]=2
  else:
   h=[max(0,v-1) for v in h]
   if name=='RECHARGE27':h[j]=2
   else:h[j]=min(2,h[j]+1+letter//3%2)
  return h[0]+3*h[1]+9*h[2]
 if name in ('ECHO49','DUPLEX_ECHO'):
  u=state//7;v=state%7;residue=((pow(letter+1,5,83)+11*u+3*v)%83)%7
  return 7*residue+v if name=='DUPLEX_ECHO' and not letter%2 else 7*v+residue
 if name=='SIPHON25':
  left=state//5;right=state%5;left=(left+1+letter%3)%5;amount=min(left,letter//3%3);return 5*(left-amount)+(right+amount)%5
 if name=='REACTION36':
  left=state//6;right=state%6;kind=letter%3
  if kind==0:left=(left+1)%6
  elif kind==1 and left:left-=1;right=(right+1)%6
  elif kind==2 and right:right-=1;left=(left+2)%6
  return 6*left+right
 if name=='PAWL21':
  wheel=state//3;pawl=state%3;distance=0 if letter%3==pawl else 1+letter//3%3;return 3*((wheel+distance)%7)+(pawl+letter%2)%3
 if name=='QUEUE25':
  left=state//5;right=state%5
  if letter&1:left=min(4,left+1)
  else:right=min(4,right+1)
  if letter%3==0:
   if left>=right:left=max(0,left-1)
   else:right=max(0,right-1)
  return 5*left+right
 if name=='BILLIARD32':
  x=state//4;direction=state%4;y=x+[1,2,-1,-2][direction]*(1+letter%3)
  if y not in range(8):direction=(direction+2)%4
  return 4*(y%8)+(direction+letter//3%2)%4
 if name=='CACHE60':
  old=list(CACHE[state]);item=letter%5;new=[item]+[x for x in old if x!=item];return CACHE.index(tuple(new[:3]))
 if name=='FERMENT25':
  sugar=state//5;enzyme=state%5;sugar=(sugar+(letter%5==0))%5;consumed=min(sugar,1+enzyme//3);return (sugar-consumed)*5+(enzyme+consumed-(letter%4==0))%5
 raise ValueError(name)

def output(name,state,letter):
 if name in ('ECHO49','DUPLEX_ECHO'):return (pow(letter+1,5,83)+11*(state//7)+3*(state%7))%83
 return (pow(2,1+state%7,83)*pow(letter+1,5,83)+17*state+3*state*state)%83

def chart(body,x):
 if body==0:return x
 exponent=2*body+1
 while gcd(exponent,82)!=1:exponent+=1
 return (pow((x+3*body)%83,exponent,83)+body*body)%83

def encrypt(name,key,text,commuting=False):
 rows=[];affine=key.get('affine') if isinstance(key,dict) else key;names=key.get('sigma') if isinstance(key,dict) else None
 for b,row in enumerate(text):
  state=0;r=[]
  for t,a in enumerate(row):
   if t in (0,28,36,ALIGN[b]):state=0
   x=output(name,state,a);state=step(name,state,a)
   if t>=49:x=(x+7*b)%83 if commuting else chart(b,x)
   r.append(names[x] if names is not None else (affine[0]*x+affine[1])%83)
  rows.append(r)
 return rows

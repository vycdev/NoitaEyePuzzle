"""Eight explicitly finite keyword priors, with no arbitrary label permutation."""
from efrt959_port_common import *
IDS=['K1','K2','R1','R2','D1','D2','D4']
DOMAIN=30*30*83
READERS=[83*a//30 for a in range(30)];BANK=set(READERS)
def alphabet(u,v):return list(dict.fromkeys([u,v]+list(range(30))))
def deck(m,u,v):
 order=alphabet(u,v);rank={a:i for i,a in enumerate(order)}
 labels=sorted(range(83),key=lambda a:(rank[a%30],a//30))
 if m in ['K2','D2']:labels=labels[::2]+labels[1::2][::-1]
 elif m in ['R1','D3']:labels=[labels[i] for i in range(0,83,3)]+[labels[i] for i in range(1,83,3)][::-1]+[labels[i] for i in range(2,83,3)]
 elif m in ['R2','D4']:labels=[labels[pow(i,3,83)] for i in range(83)]
 assert sorted(labels)==list(range(83));return labels

def increments(m,u,v):
 rank={a:i for i,a in enumerate(alphabet(u,v))}
 return [(rank[a]+1 if m=='K1' else 3*rank[a]+1 if m=='K2' else pow(rank[a]+1,2,83) if m=='R1' else pow(rank[a]+1,3,83))%83 for a in range(30)]
def advance(m,d,a,u,v):
 k=alphabet(u,v).index(a)
 if m in ['D1','D2']:
  # Advance, then a letter-specific site permutation preserving bank/complement.
  d=d[1:]+d[:1]
  groups=[READERS,[i for i in range(83) if i not in BANK]]
  if m=='D1':
   for group in groups:
    i=k%len(group);j=(k+u+v+1)%len(group)
    d[group[i]],d[group[j]]=d[group[j]],d[group[i]]
  else:
   for group in groups:
    # Read the group by a keyword-ranked perfect shuffle, then reflect a prefix.
    n=min(len(group),2+(k%12)*2);g=group[:n];values=[d[i] for i in g][::-1]
    for i,x in zip(g,values):d[i]=x
 elif m=='D3':
  left=d[:42];right=d[42:];d=[x for pair in zip(left,right) for x in pair]+left[41:]
  cut=k+1;d=d[cut:]+d[:cut]
 elif m=='D4':
  site=READERS[k];x=d.pop(site);d.insert(0,x);d=d[1:]+d[:1]
 return d

def encode(m,key,pt):
 u,v,q=key;assert 0<=u<30 and 0<=v<30 and 0<=q<83
 D=deck(m,u,v);out=[];order=alphabet(u,v)
 for b in pt:
  row=[];x=q;d=D[q:]+D[:q]
  inc=increments(m,u,v) if m[0]!='D' else None
  for a in b:
   if inc is not None:x=(x+inc[a])%83;row.append(D[x])
   else:row.append(d[READERS[order.index(a)]]);d=advance(m,d,a,u,v)
  out.append(row)
 return out

def decode(m,key,ct):
 u,v,q=key;D=deck(m,u,v);order=alphabet(u,v);out=[]
 for body in ct:
  x=q;d=D[q:]+D[:q];row=[]
  if m[0]!='D':
   pos={y:i for i,y in enumerate(D)};inv={z:a for a,z in enumerate(increments(m,u,v))}
   for y in body:
    z=pos[y];a=inv.get((z-x)%83)
    if a is None:return None
    row.append(a);x=z
  else:
   for y in body:
    j=d.index(y)
    if j not in BANK:return None
    a=order[READERS.index(j)];row.append(a);d=advance(m,d,a,u,v)
  out.append(row)
 return out

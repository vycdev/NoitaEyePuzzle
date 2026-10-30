"""Unchanged pinned key generator and encoder, copied from step142 specification."""
C=.015673386

def make_key(p,r):
 n,a,f,m=p['n'],p['a'],p['f'],p['m'];sites=list(range(n));read=r.sample(sites,a)
 F=read+r.sample([x for x in sites if x not in read],f-a);F=set(F);G=set(sites)-F
 S=list(range(n))
 for group in [sorted(F),sorted(G)]:
  v=r.sample(group,len(group))
  for x,y in zip(group,v):S[x]=y
 xf=r.sample(sorted(F),len(F));xn=r.sample(sorted(G),len(G));cross=[]
 for x,y in zip(xf,xn):
  if r.random()<C:S[x],S[y]=S[y],S[x];cross.append([x,y])
 actions=[];pairs=[]
 for letter in range(a):
  for attempt in range(100000):
   T=list(range(n));ps=[]
   for _ in range(m):
    x=r.randrange(n);crossing=r.random()<C;region=(G if x in F else F) if crossing else (F if x in F else G)
    choices=sorted(region-{x});y=r.choice(choices);T[x],T[y]=T[y],T[x];ps.append([x,y])
   U=[S[x] for x in T]
   if read[letter] not in [U[x] for x in read]:break
  else:raise RuntimeError('key rejection cap')
  actions.append(U);pairs.append(ps)
 # Gauge D=identity by labelling sites with initial ciphertext labels.
 D=r.sample(sites,n);inv=[D.index(x) for x in sites]
 key={'n':n,'a':a,'m':m,'deck':sites,'read':[D[x] for x in read],
      'S':[D[S[inv[x]]] for x in sites], 'actions':[[D[U[inv[x]]] for x in sites] for U in actions],
      'F':sorted(D[x] for x in F),'pairs':[[[D[x],D[y]] for x,y in ps] for ps in pairs]}
 return key

def encode(k,pt):
 out=[]
 for row in pt:
  D=k.get('deck',list(range(k['n']))).copy();ct=[]
  for a in row:
   ct.append(D[k['read'][a]]);D=[D[x] for x in k['actions'][a]]
  out.append(ct)
 return out

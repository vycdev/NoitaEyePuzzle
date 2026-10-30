"""Independent face-to-site replay and positional action reconstruction."""
def inverse(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q

def multiply(p,q):return [p[x] for x in q]
def actions(k):
 n=len(k['deck']);A=len(k['read']);T=[];memo={}
 for pairs in k['tapes']:
  p=list(range(n))
  for x,y in pairs:p[x],p[y]=p[y],p[x]
  T.append(p)
 def choose(history,a):
  if k['id'] in ('K0','LF4'):return k['actions'][a]
  tag=(tuple(history),a)
  if tag in memo:return memo[tag]
  if k['id']=='AS8':u=k['actions'][(a+sum(history))%A][:]
  elif k['id']=='EQ8':
   distance=0
   if history:
    for j in range(len(history)-2,-1,-1):
     if history[j]==history[-1]:distance=len(history)-1-j;break
   u=k['actions'][(a+distance)%A][:]
  elif k['id']=='LC8':
   g=T[history[0]] if len(history)==8 else list(range(n))
   u=multiply(multiply(inverse(g),k['actions'][a]),g)
  elif k['id']=='CW8':
   x=list(range(n));y=list(range(n));p=[None]*(8-len(history))+history
   for b in p[:4]:
    if b is not None:x=multiply(x,T[b])
   for b in p[4:]:
    if b is not None:y=multiply(y,T[b])
   comm=multiply(multiply(multiply(inverse(x),inverse(y)),x),y)
   u=multiply(k['actions'][a],comm)
  else:raise ValueError(k['id'])
  emitted=k['read'][a];origins={u[p] for p in k['read']}
  if emitted in origins:
   spare=next(p for p in range(n) if p not in origins)
   u=[spare if p==emitted else emitted if p==spare else p for p in u]
  assert all(u[p]!=emitted for p in k['read'])
  assert sorted(u)==list(range(n));memo[tag]=u;return u
 return choose

def codec(k,seq,decode=False):
 n=len(k['deck']);A=len(k['read']);read=k['read'];spare=min(set(range(n))-set(read));choose=actions(k)
 pos=inverse(k['deck']);history=[];last=None;out=[];guards=0
 for v in seq:
  sites=read[:] if k['id']!='LF4' else [read[(sum(history)-a)%A] for a in range(A)]
  effective=pos[:]
  if k['id']=='LF4' and last is not None and effective[last] in sites:
   face=effective.index(spare);effective[face],effective[last]=effective[last],effective[face];guards+=1
  a=sites.index(effective[v]) if decode else v
  c=v if decode else effective.index(sites[a]);assert c!=last
  out.append(a if decode else c)
  u=choose(history,a);inv=inverse(u);pos=[inv[site] for site in pos];last=c
  history=(history+[a])[-k['H']:] if k['H'] else []
 return dict(out=out,guards=guards,state=dict(D=inverse(pos),h=history,last=-1 if last is None else last))

def verify(q):
 k=q['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n))
 assert len(k['read'])==len(set(k['read']))<n and all(sorted(u)==list(range(n)) for u in k['actions'])
 chars=0
 for p,c,t in zip(q['pt'],q['S'],q['trace']):
  d=codec(k,c,True);e=codec(k,p)
  assert d['out']==p and e['out']==c and d['guards']==e['guards']==t['guards']
  if q['id']!='LF4':assert t['guards']==0
  chars+=len(p)
 return chars

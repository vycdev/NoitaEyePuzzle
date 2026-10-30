"""Independent inverse-location codec for all six frozen arms."""
def inv(v):
 out=[0]*len(v)
 for i,x in enumerate(v):out[x]=i
 assert sorted(v)==list(range(len(v)))
 return out
def codec(k,seq,decode=False):
 pos=inv(k['deck']);actions=[inv(x) for x in k['actions']];base=inv(k['S']);q=[None]*k['d'];last=None;out=[];guards=selected=0
 for v in seq:
  shift=0 if k['kind']=='K0' else sum(x+1 for x in q if x is not None)
  sites=[2*((a+shift)%41) if k['kind']=='RAIL' else k['read'][(a+shift)%len(k['read'])] for a in range(len(k['read']))]
  if k['guard'] and last is not None and pos[last] in sites:sites[sites.index(pos[last])]=k['spare'];guards+=1
  if decode:c=v;a=sites.index(pos[c]);out.append(a)
  else:a=v;c=pos.index(sites[a]);out.append(c)
  selected+=int(k['guard'] and sites[a]==k['spare'])
  old=q.pop(0) if q else a;pos=[(base if old is None else actions[old])[i] for i in pos]
  if k['d']:q.append(a)
  last=c
 return out,guards,selected
def verify(p):
 k=p['key']
 for tape,action in zip(k['tapes'],k['actions']):
  z=list(range(83))
  for x,y in tape:z[x],z[y]=z[y],z[x]
  assert action==[k['S'][i] for i in z]
 guards=selected=0
 for a,c in zip(p['pt'],p['S']):
  out,g,s=codec(k,a);assert out==c and codec(k,c,True)[0]==a and direct(k,a)==(out,g,s) and direct(k,c,True)[0]==a;guards+=g;selected+=s
 assert (guards,selected)==(p['guards'],p['selected_guards'])
 return sum(map(len,p['pt']))
def direct(k,seq,decode=False):
 deck=k['deck'][:];q=[None]*k['d'];last=None;out=[];guards=selected=0
 for v in seq:
  shift=0 if k['kind']=='K0' else sum(x+1 for x in q if x is not None)
  sites=[2*((a+shift)%41) if k['kind']=='RAIL' else k['read'][(a+shift)%len(k['read'])] for a in range(len(k['read']))]
  face=[deck[s] for s in sites]
  if k['guard'] and last is not None and last in face:
   i=face.index(last);face[i]=deck[k['spare']];guards+=1
  else:i=-1
  a=face.index(v) if decode else v;c=face[a];out.append(a if decode else c);selected+=int(i==a)
  old=q.pop(0) if q else a;U=k['S'] if old is None else k['actions'][old];deck=[deck[i] for i in U]
  if k['d']:q.append(a)
  last=c
 return out,guards,selected

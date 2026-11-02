"""Separate decoder: move each face's location by the inverse gather action."""
def decode(cipher,key):
 loc=[0]*83
 for p,c in enumerate(key['deck']):loc[c]=p
 pending=[-1]*key.get('d',0);R=key['read'];names={p:a for a,p in enumerate(R)};last=None;plain=[]
 for face in cipher:
  physical=loc[face]
  if key.get('guard',True) and last is not None and loc[last]in names:
   spare=key.get('spare',next(p for p in range(83)if p not in names))
   if physical==spare:physical=loc[last]
  shift=sum(x+1 for x in pending if x>=0)if key.get('irreg',key.get('kind')=='IRREG')else 0
  a=(names[physical]-shift)%len(R);plain.append(a)
  due=pending[0]if pending else a
  mapping=key['S']if due<0 else key['actions'][due];inverse=[0]*83
  for p,q in enumerate(mapping):inverse[q]=p
  loc=[inverse[p]for p in loc]
  if pending:pending=pending[1:]+[a]
  last=face
 return plain

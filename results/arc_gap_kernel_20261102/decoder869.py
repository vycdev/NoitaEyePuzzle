"""Separate inverse-location decoder; does not import forward codec."""
def decode(cipher,key):
 position=[0]*len(key['deck'])
 for p,c in enumerate(key['deck']):position[c]=p
 inverse=[]
 for pull in [key['S'],*key['actions']]:
  v=[0]*len(pull)
  for dst,src in enumerate(pull):v[src]=dst
  inverse.append(v)
 read=key['read'];lookup={p:i for i,p in enumerate(read)};d=key['d'];pending=[None]*d;out=[];A=len(read);r=key.get('r',1)
 for c in cipher:
  a=(lookup[position[c]]-r*sum(x+1 for x in pending if x is not None))%A;out.append(a)
  old=pending.pop(0)if d else a;iv=inverse[0 if old is None else old+1];position=[iv[p]for p in position]
  if d:pending.append(a)
 return out

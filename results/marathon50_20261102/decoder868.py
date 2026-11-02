"""Independent label-position inverse; never imports the forward codec."""
def decode(cipher,key,quarantine):
 position=[0]*83
 for site,label in enumerate(key['deck']):position[label]=site
 inverse=[]
 for pull in [key['S'],*key['actions']]:
  v=[0]*83
  for dst,src in enumerate(pull):v[src]=dst
  inverse.append(v)
 read=key['read'];readset=set(read);lookup={p:i for i,p in enumerate(read)};pending=[None]*3;previous=[];out=[];A=len(read)
 for face in cipher:
  blocked=previous[-1:]
  if len(previous)>1 and pending[-1]!=A-1:blocked+=previous[-2:-1]
  if quarantine:
   for label in blocked:
    site=position[label]
    if site in readset:
     occupied={position[z]for z in blocked};dest=next(p for p in range(83)if p not in readset and p not in occupied)
     other=position.index(dest);position[label],position[other]=dest,site
  a=(lookup[position[face]]-sum(v+1 for v in pending if v is not None))%A
  out.append(a);old=pending.pop(0);iv=inverse[0 if old is None else old+1];position=[iv[p]for p in position];pending.append(a);previous.append(face)
 return out

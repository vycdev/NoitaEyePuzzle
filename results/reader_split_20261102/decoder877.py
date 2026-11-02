"""Independent inverse-face-location decoder; never calls encoder or pull maps."""
def decode(cipher,key,wrong=False):
 pos={face:p for p,face in enumerate(key['deck'])};A=len(key['read']);pending=[None]*key['d'];out=[];last=None;guards=selected=0
 for t,face in enumerate(cipher):
  p=pos[face];active=key['guard']and last is not None and pos[last]in key['read']
  if active:
   guards+=1
   if p==key['spare']:p=pos[last];selected+=1
  shift=t if key['naming']==2 else sum(x+1 for x in pending if x is not None)
  if wrong:shift+=1
  a=(key['read'].index(p)-(shift if key['naming']else 0))%A
  old=pending.pop(0)if pending else a;action=key['S']if old is None else key['actions'][old]
  inverse={origin:destination for destination,origin in enumerate(action)}
  for f in pos:pos[f]=inverse[pos[f]]
  if key['d']:pending.append(a)
  out.append(a);last=face
 return out,guards,selected

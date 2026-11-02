"""Separate inverse-location decoder: no encoder or deck-pull imports."""
def decode(cipher,key):
 n=len(key['deck']);A=len(key['read']);position={face:site for site,face in enumerate(key['deck'])}
 inv=[]
 for action in key['actions']+[key['S']]:
  back=[None]*n
  for destination,origin in enumerate(action):back[origin]=destination
  inv.append(back)
 pending=[None]*key['d'];plain=[];last=None;guards=0
 for face in cipher:
  if key.get('guard') and last is not None and position[last] in key['read']:
   x,y=position[last],key['spare'];position={c:y if p==x else x if p==y else p for c,p in position.items()};guards+=1
  shift=sum(a+1 for a in pending if a is not None)
  j=key['read'].index(position[face]);a=(j-shift)%A if key['kind']=='IRREG' else j
  old=pending.pop(0) if pending else a;undo=inv[A if old is None else old]
  position={c:undo[p] for c,p in position.items()}
  if key['d']:pending.append(a)
  plain.append(a);last=face
 return plain,guards

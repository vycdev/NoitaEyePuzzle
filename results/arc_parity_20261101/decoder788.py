"""Independent label-location decoder, including the existing K0 guard."""
def decode(cipher,key):
 n=len(key['deck']);A=len(key['read']);d=key['d'];position=[0]*n
 for p,label in enumerate(key['deck']):position[label]=p
 inverse=[]
 for permutation in key['actions']+[key['S']]:
  undo=[0]*n
  for dst,src in enumerate(permutation):undo[src]=dst
  inverse.append(undo)
 q=[None]*d;out=[];last=None;guards=0
 for label in cipher:
  if key.get('guard')and last is not None and position[last]in key['read']:
   a,b=position[last],key['spare']
   position=[b if p==a else a if p==b else p for p in position];guards+=1
  shift=sum(v+1 for v in q if v is not None)
  if key['kind']=='RAIL':
   letter=next(j for j in range(A)if 2*((j+shift)%41)==position[label])
  else:
   readindex=key['read'].index(position[label]);letter=(readindex-shift)%A if key['kind']=='IRREG'else readindex
  leaving=q[0]if d else letter;u=inverse[A if leaving is None else leaving]
  position=[u[p]for p in position]
  if d:q=q[1:]+[letter]
  out.append(letter);last=label
 return out,guards

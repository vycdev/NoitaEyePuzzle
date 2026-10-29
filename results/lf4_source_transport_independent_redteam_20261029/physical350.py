"""LF4/K0 synthetic physical codec, independent pull and inverse-location implementations."""
from itertools import permutations,product

def pull(key,seq,arm,decode=False):
 deck=key['deck'][:];read=key['read'];actions=key['actions'];A=len(read);hist=[];previous=None;result=[]
 if arm not in ('LF4','K0'):raise ValueError('arm')
 for x in seq:
  frame=deck[:]
  if previous is not None and frame.index(previous) in read:
   p=frame.index(previous);q=next(i for i in range(len(deck)) if i not in read);frame[p],frame[q]=frame[q],frame[p]
  bank=[frame[p] for p in read]
  if decode:
   if x not in bank:raise ValueError('ciphertext outside reader')
   j=bank.index(x);a=(sum(hist)-j)%A if arm=='LF4' else j;c=x
  else:
   a=x
   if not 0<=a<A:raise ValueError('plaintext outside alphabet')
   j=(sum(hist)-a)%A if arm=='LF4' else a;c=bank[j]
  if c==previous:raise ValueError('double')
  result.append(a if decode else c);previous=c;deck=[deck[p] for p in actions[a]];hist=(hist+[a])[-3:]
 return result

def locations(key,seq,arm,decode=False):
 read=key['read'];A=len(read);positions=[0]*len(key['deck'])
 for i,v in enumerate(key['deck']):positions[v]=i
 hist=[];last=None;out=[]
 for x in seq:
  inv={p:v for v,p in enumerate(positions)}
  if last is not None and positions[last] in read:
   p=positions[last];spare=next(i for i in range(len(positions)) if i not in read);inv[p],inv[spare]=inv[spare],inv[p]
  bank=[inv[p] for p in read]
  if decode:
   if x not in bank:raise ValueError('ciphertext outside reader')
   j=bank.index(x);a=(sum(hist)-j)%A if arm=='LF4' else j;c=x
  else:
   a=x;j=(sum(hist)-a)%A if arm=='LF4' else a;c=bank[j]
  if c==last:raise ValueError('double')
  out.append(a if decode else c);last=c
  inverse=[0]*len(positions)
  for dest,src in enumerate(key['actions'][a]):inverse[src]=dest
  positions=[inverse[p] for p in positions];hist=(hist+[a])[-3:]
 return out

def test():
 actions=[[1,0,2,3,4],[0,2,1,3,4]];cases=0
 for deck in permutations(range(5)):
  key={'deck':list(deck),'read':[0,2],'actions':actions}
  for n in range(7):
   for word in product(range(2),repeat=n):
    for arm in ('LF4','K0'):
     c=pull(key,word,arm);assert c==locations(key,word,arm)
     assert pull(key,c,arm,True)==list(word)==locations(key,c,arm,True)
     cases+=1
 return cases
if __name__=='__main__':print(test())

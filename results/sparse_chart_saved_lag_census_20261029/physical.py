"""Card-location codec. Development consulted 283 physical.py: not source-blind."""
def codec(key, data, decoding):
 n=len(key['deck']); loc=[0]*n
 for p,card in enumerate(key['deck']):loc[card]=p
 inv=[]
 for action in key['actions']:
  assert sorted(action)==list(range(n)); q=[0]*n
  for p,v in enumerate(action):q[v]=p
  inv.append(q)
 reads=key['read']; A=len(reads); memory=[A]*key.get('H',0); last=None; spare=min(set(range(n))-set(reads)); output=[]; guards=0
 for token in data:
  positions=list(loc)
  if key['id']!='TB3':
   for a in memory:
    if a<A:
     for x,y in key['chart_pairs'][a]: positions=[y if v==x else x if v==y else v for v in positions]
  if last is not None and positions[last] in reads:
   other=positions.index(spare); positions[last],positions[other]=positions[other],positions[last];guards+=1
  if decoding:
   card=token; letter=reads.index(positions[card]);output.append(letter)
  else:
   letter=token;card=positions.index(reads[letter]);output.append(card)
  assert card!=last
  loc=[inv[letter][v] for v in loc];last=card
  if memory:memory=(memory+[letter])[-len(memory):]
 return output,guards

def verify(q):
 k=q['key']; n=len(k['deck']); assert n==83 and sorted(k['deck'])==list(range(n)); assert len(set(k['read']))==len(k['read']); F=set(k['regionF']);N=set(k['regionN']); assert F|N==set(range(n)) and not F&N
 assert sorted(k['S'])==list(range(n)) and len(k['actions'])==len(k['read'])==len(k['pairs'])
 for action,swaps in zip(k['actions'],k.get('core_pairs',k['pairs'])):
  assert len(swaps)==(k['m'] if k['id']=='TB3' else 8)
  order=list(range(n))
  for x,y in swaps:
   assert 0<=x<n and 0<=y<n and x!=y
   order[x],order[y]=order[y],order[x]
  assert action==[k['S'][i] for i in order]
 for pairs in k.get('chart_pairs',[]):
  for x,y in pairs:assert x!=y and (x in k['read'] or y in k['read']) and ((x in F and y in F) or (x in N and y in N))
 assert len(q['pt'])==len(q['S'])==len(q['trace'])==9
 for p,c,t in zip(q['pt'],q['S'],q['trace']):
  decoded,gd=codec(k,c,True);encoded,ge=codec(k,p,False);assert decoded==p and encoded==c and gd==ge==t['guards']
 return sum(map(len,q['S']))

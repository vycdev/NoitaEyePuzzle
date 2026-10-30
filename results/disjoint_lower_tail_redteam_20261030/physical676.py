"""Direct deck simulation, encoding and decoding synthetic original packets."""
def codec(k,seq,decode=False):
 deck=k['deck'][:];n=len(deck);q=[None]*k['d'];history=[];last=None;out=[];guards=chosen=0
 for val in seq:
  shift=0 if k['kind']=='K0' else sum(history) if k['kind']=='LF4' else sum(x+1 for x in q if x is not None)
  sites=[]
  for a in range(len(k['read'])):
   site=2*((a+shift)%(n//2)) if k['kind']=='RAIL' else k['read'][(shift-a if k['kind']=='LF4' else a+shift)%len(k['read'])]
   if k['guard'] and last is not None and deck[site]==last:site=k['spare'];guards+=1
   sites.append(site)
  a=sites.index(deck.index(val)) if decode else val
  card=val if decode else deck[sites[a]];out.append(a if decode else card)
  chosen+=int(k['guard'] and sites[a]==k['spare'])
  old=a if not k['d'] else q.pop(0);move=k['S'] if old is None else k['actions'][old]
  deck=[deck[move[i]] for i in range(n)]
  if k['d']:q.append(a)
  if k['kind']=='LF4':history=(history+[a])[-3:]
  last=card
 return out,guards,chosen
def verify(q):
 k=q['key'];guards=chosen=0
 if 'tapes' in k:
  for tape,action in zip(k['tapes'],k['actions']):
   p=list(range(len(k['deck'])))
   for a,b in tape:p[a],p[b]=p[b],p[a]
   assert [k['S'][x] for x in p]==action
 for p,c in zip(q['pt'],q['S']):
  encoded,g,h=codec(k,p);assert encoded==c and codec(k,c,True)[0]==p
  guards+=g;chosen+=h
 assert guards==q['guards'] and chosen==q['selected_guards']
 return sum(map(len,q['pt']))

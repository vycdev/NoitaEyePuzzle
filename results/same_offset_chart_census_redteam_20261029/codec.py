#!/usr/bin/env python3
"""Independent scatter replay for the four pinned producer codecs."""
def scatter(k,msg,decode=False):
 deck=k['deck'][:]; hist=[]; recent=[]; out=[]
 for value in msg:
  sites=k['read'][:]
  if k.get('id')=='TS4':
   for a in hist: sites=[k['fast'][a][x] for x in sites]
  banned=recent[-1:]
  for c in banned:
   p=deck.index(c)
   if p in sites:
    t=next(x for x in range(83) if x not in sites and deck[x] not in banned)
    deck[p],deck[t]=deck[t],deck[p]
  if decode:
   bank={deck[p]:a for a,p in enumerate(sites)}; a=bank[value]; c=value
  else: a=value;c=deck[sites[a]]
  out.append(a if decode else c)
  nxt=[None]*83
  inverse=[0]*83
  for dest,source in enumerate(k['actions'][a]): inverse[source]=dest
  for source,value2 in enumerate(deck):nxt[inverse[source]]=value2
  deck=nxt;hist=(hist+[a])[-4:];recent=(recent+[c])[-4:]
 return out

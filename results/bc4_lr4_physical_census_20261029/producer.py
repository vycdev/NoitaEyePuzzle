"""Production gather codec; key construction is independent of the 238 oracle."""
import itertools
from candidate import PRF,make_key

def encode(key,seq,namespace=249000000,trace=False):
 A=len(key['read']);deck=key['deck'][:];h=[A]*key['H']; out=[];states=[];cache={}
 for x in seq:
  alias=list(range(A))
  if key['id']=='LR4':
   syndrome=sum(w*v for w,v in zip(key['weights'],h))%6
   for j,block in enumerate(key['triples']):
    p=list(itertools.permutations(range(len(block))));p=p[(syndrome+(key['offsetN'] if j else key['offsetF']))%len(p)]
    for i,a in enumerate(block):alias[a]=block[p[i]]
  a=alias[key['pi'][x]];c=deck[key['read'][a]]
  if key['id']=='BC4':
   tag=tuple(h)
   if tag not in cache:
    v=list(range(len(deck))); r=PRF(namespace,'context',key['id'],key['trial'],h)
    for pool in [key['nonF'],key['nonN']]:
     order=r.shuffle(pool)
     for j in range(0,min(4,len(order)-1),2):
      if r.below(2):v[order[j]],v[order[j+1]]=v[order[j+1]],v[order[j]]
    cache[tag]=v
   U=[key['actions'][a][i] for i in cache[tag]]
  else:U=key['actions'][a]
  if trace:states.append(dict(deck=deck[:],h=h[:],a=x,physical=a,c=c,U=U[:]))
  out.append(c);deck=[deck[i] for i in U]
  if key['H']:h=h[1:]+[key['pi'][x]]
 return out,states

from fl1024_common import *
def oracle(ct,known,actions,N=6,A=2):
 # Enumerate every legal keyword and complete naming; decode in a separate
 # forward physical positions-of-cards representation, not lazy engine sites.
 hits=set()
 for w,rows in actions.items():
  inverse=[[P.index(p)for p in range(N)]for P in rows]
  for q in itertools.permutations(range(N)):
   texts=[];valid=True
   for b,cipher in enumerate(ct):
    positions=list(q);text=[]
    for t,y in enumerate(cipher):
     p=positions[y]
     if p%3 or p//3>=A:valid=False;break
     a=p//3
     if t<len(known[b])and known[b][t]>=0 and a!=known[b][t]:valid=False;break
     text.append(a);positions=[inverse[a][p]for p in positions]
    if not valid:break
    texts.append(tuple(text))
   if valid:hits.add((w,q,tuple(texts)))
 return hits

def sig(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))


import itertools
# Conservative model: starts later than the max observed common prefix; at
# BE clocks 2..6 mask either body, or both only if same child at prior fork.
# Group membership inferred from the fixed supplied plaintext opening tree.
def run(bodies,A):
 def lcp(x,y):
  return next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))
 opens=[max(lcp(bodies[i],bodies[j]) for j in range(9) if j!=i) for i in (1,2)]
 out=[]
 for L in (3,4):
  for a in range(opens[0]+1,len(bodies[1])-4-L+1):
   for b in range(opens[1]+1,len(bodies[2])-5-L+1):
    failures=[]
    for motif in itertools.product(range(A),repeat=L):
     bad={}
     for i,start,off in ((1,a,4),(2,b,5)):
      for shift in (0,off):
       for j in range(L):
        t=start+shift+j
        if bodies[i][t]!=motif[j]:bad.setdefault(t,[]).append((i,t,bodies[i][t],j,motif[j]))
     witness=None
     for t,cells in sorted(bad.items()):
      if not 2<=t<=6 or (len(cells)>1 and bodies[1][t-1]!=bodies[2][t-1]):witness=cells;break
     if witness is None:return {'zero_proved':False,'possible':[L,a,b,list(motif)],'opens':opens}
     failures.append(witness)
    out.append({'length':L,'starts':[a,b],'failures':failures})
 return {'zero_proved':True,'opens':opens,'placements':out}

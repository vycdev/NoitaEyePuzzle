"""Independent inverse-location state: current plaintext drives each update."""
def invert(p):
 q=[0]*len(p)
 for i,v in enumerate(p):q[v]=i
 return q
def codec(k,seq,decode=False,trace=False):
 loc=invert(k['deck']);invactions=[invert(a) for a in k['actions']];prev=None;out=[];steps=[]
 for v in seq:
  sites=k['read'][:]; idx=sites.index(loc[prev]) if prev is not None and loc[prev] in sites else -1
  if idx>=0:sites[idx]=k['spare']
  a=sites.index(loc[v]) if decode else v
  c=v if decode else loc.index(sites[a]);out.append(a if decode else c)
  loc=[invactions[a][x] for x in loc];prev=c
  if trace:steps.append((c,a,idx>=0,idx==a,invert(loc)))
 return out,steps

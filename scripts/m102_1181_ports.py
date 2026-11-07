"""Complete labelled-port assignment once output coordinates are fixed.

Observed output history fixes the context independently of letter names.
For each context, legal banks are injective letter->output maps. Cribs reserve
both endpoints; unobserved entries are completed by ENUM_HALL83 matching.
"""
from m102_1181_models import *
defs(ROOT/'scripts/m101_1175_decoder.py',{'matching'},globals())

def fixed_ports(raw,crib=None,order=1,n=83,A=27,reset_rule=reset,mutant=False):
 observed=collections.defaultdict(dict);assigned=collections.defaultdict(dict);contexts=[]
 for b,row in enumerate(raw):
  context=();cc=[]
  for t,x in enumerate(row):
   if reset_rule(b,t):context=()
   cc.append(context)
   a=crib[b][t] if crib is not None and b<len(crib) and t<len(crib[b]) else None
   if a is not None:
    if (x in observed[context] and observed[context][x]!=a and not mutant) or (a in assigned[context] and assigned[context][a]!=x):return None
    observed[context][x]=a;assigned[context][a]=x
   context=(context+(x,))[-order:]
  contexts.append(cc)
 pt=[]
 for b,row in enumerate(raw):
  ans=[]
  for t,x in enumerate(row):
   ctx=contexts[b][t]
   if x not in observed[ctx]:
    avail=[a for a in range(A) if a not in assigned[ctx]]
    if not avail:return None
    a=avail[0];assigned[ctx][a]=x;observed[ctx][x]=a
   known_a=crib[b][t] if crib is not None and b<len(crib) and t<len(crib[b]) else None
   ans.append(known_a if known_a is not None else observed[ctx][x])
  pt.append(ans)
 full={}
 for ctx,known in assigned.items():
  dom=[(1<<n)-1]*A
  for a,x in known.items():dom[a]=1<<x
  q=[known.get(a,0) for a in range(A)] if mutant else matching(dom)
  if q is None:return None
  full[','.join(map(str,ctx))]=q
 return dict(plaintext=pt,banks=full,contexts=contexts)

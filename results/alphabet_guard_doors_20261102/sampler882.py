"""Frozen bank law and rejection sampler. Interface accepts key-only data."""
from laws882 import *
def bank_gaps(A,spec,rng):
 if spec['kind']=='natural':
  from laws882 import Bank
  return Bank([(p+1)%83 for p in range(83)],A).draw(rng)
 n1,n2,n3,n5=[spec.get(q,0)for q in ['n1','n2','n3','n5']];gaps=[1]*n1+[2]*n2+[3]*n3+[5]*n5+[4]*(A-n1-n2-n3-n5);extra=83-sum(gaps);assert extra>=0 and len(gaps)==A;gaps[-1]+=extra;rng.shuffle(gaps);p=rng.randrange(83);out=[]
 for g in gaps:out.append(p);p=(p+g)%83
 return out

def make(base,route,spec):
 A=base['A'];rng=random.Random(int(digest([882,'sampler',base['trial'],A,spec])[:16],16));k=copy.deepcopy(base['ir']);k['S']=[(p+1)%83 for p in range(83)];k['read']=bank_gaps(A,spec,rng);R=set(k['read']);extra=[p for p in range(83)if p not in R];rng.shuffle(extra);k['regionF']=k['read']+extra[:41-A];k['regionN']=[p for p in range(83)if p not in k['regionF']]
 k['factor']='111'if route=='W'else'010';k['bank_price_fixed_S']=None
 # This path uses the original K0P support and eight-swap proposal.
 if spec.get('mode',0)==0:z=build(k,base['seed'],k['factor'],'W')
 else:
  # Same original proposal, further rejection of cross-bank transpositions.
  # Native exported builder implements this exact conditional law.
  from searchstage882 import native_key
  z=native_key(k,base['seed'],route,spec['mode'])
 if z.get('not_built'):return z
 z.update(tape_route=route,sampler_spec=spec);z['tape_hash']=digest([z['S'],z['read'],z['actions'],z['tapes']]);return z

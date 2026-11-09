"""Exact necessary image/Hall root filter. No Eye access on import."""
from cg1226_strict_transport import *
FULL=(1<<83)-1
@lru_cache(None)
def reachable(i,n):
 ss={0}
 for _ in range(n):ss={advance(i,s,a) for s in ss for a in range(27)}
 return tuple(sorted(ss))
@lru_cache(maxsize=100000)
def transport_image(index,round_number,key,b,t):
 d=designs()[index];d['transport_round']=round_number
 aa=atlas_for(d,key,b,t);n=t-max(x for x in [0,28,36] if x<=t);qq={context(index,s)for s in reachable(index,n)};mask=0
 for q in qq:
  for a in range(27):mask |= 1<<aa[3*a+q if index%2==0 else a+27*q]
 return mask
def matching(dom):
 owner=[-1]*83;order=sorted(dom,key=lambda g:dom[g].bit_count())
 def aug(g,seen):
  bits=dom[g]
  while bits:
   bit=bits&-bits;bits-=bit;x=bit.bit_length()-1
   if seen[x]:continue
   seen[x]=True
   if owner[x]<0 or aug(owner[x],seen):owner[x]=g;return True
  return False
 for g in order:
  if not aug(g,[False]*83):return None,g
 return {g:x for x,g in enumerate(owner) if g>=0},None
def keyroot(d,key,ct):
 if not strict_spans(ct):return dict(status='REJECTS',key=key,constraint='STRICT_PER_SPAN_NONIDENTITY_INPUT_RULE'),{g:FULL for row in ct for g in row}
 dom={g:FULL for row in ct for g in row};i=d['index'];intersections=0
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   prev=dom[g];im=transport_image(i,d["transport_round"],key,b,t);dom[g]&=im;intersections+=1
   if not dom[g]:return dict(status='REJECTS',key=key,constraint='EMPTY_INVERSE_NAME_INTERSECTION',body=b,cell=t,glyph=g,previous_domain_hex=hex(prev),occupied_image_hex=hex(im),intersections=intersections),dom
 m,bad=matching(dom)
 if m is None:return dict(status='REJECTS',key=key,constraint='HALL_MATCHING_FAILURE',first_unmatched_glyph=bad,domain_sizes={str(g):v.bit_count() for g,v in dom.items()},intersections=intersections),dom
 return dict(status='SURVIVES',key=key,inverse_name_matching=m,minimum_domain_size=min(v.bit_count() for v in dom.values()),intersections=intersections),dom
def root(d,ct,all_keys=False):
 tick=time.monotonic();rows=[]
 for key in d['orientation_keys']:
  r,_=keyroot(d,key,ct);rows.append(r)
  if r['status']=='SURVIVES' and not all_keys:break
 ok=any(r['status']=='SURVIVES' for r in rows)
 return dict(status='SURVIVES' if ok else 'REJECTS',seconds=time.monotonic()-tick,keys_tested=len(rows),rows=rows,complete_exclusion=not ok)
if __name__=='__main__':
 spec=read(sys.argv[1]);write(sys.argv[2],root(spec['host'],spec['ct'],spec.get('all_keys',False)))

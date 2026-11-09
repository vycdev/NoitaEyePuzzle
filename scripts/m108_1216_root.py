"""Exact necessary image/Hall root filter. No Eye access on import."""
from m108_1216_models import *
FULL=(1<<83)-1
@lru_cache(None)
def reachable(i,n):
 ss={0}
 for _ in range(n):ss={advance(i,s,a) for s in ss for a in range(27)}
 return tuple(sorted(ss))
@lru_cache(maxsize=100000)
def image(i,key,n):
 aa=atlas(i,key,n);qq={context(i,s) for s in reachable(i,n)};mask=0
 for q in qq:
  for a in range(27):mask|=1<<aa[(3*a+q)%83 if i%2==0 else (a+27*q)%83]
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
 dom={g:FULL for row in ct for g in row};i=d['index'];intersections=0
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   prev=dom[g];im=image(i,key,local(b,t));dom[g]&=im;intersections+=1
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
def load_packets(names=None):
 old=ROOT/'results/pfxsplit_1209_20261108';names=names or ['Eye_PFXWORD7']+[f'Eye_{d}_parent{i}' for d in ('PFXWORD7','PFXCOUNT7') for i in range(4)];out=[]
 for n in names:
  p=read(old/f'SEAL_{n}.json')['input'];assert pin(ROOT/p['path'])==p
  spec=read(ROOT/p['path']);out.append((n,spec['ct']))
 return out
if __name__=='__main__':
 spec=read(sys.argv[1]);write(sys.argv[2],root(spec['host'],spec['ct'],spec.get('all_keys',False)))

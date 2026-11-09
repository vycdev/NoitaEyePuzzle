"""Sound S3 plaintext-equality root with exact pair-domain certificates.

For each glyph g, x[g] is its physical image under the common inverse naming.
Every S3 equality is al_c(x[g]) == al_d(x[h]), with al from that host's
unchanged public transport. State reachability and injective naming are kept
as necessary conditions. No reset or replacement transport is introduced.
"""
from s3c1230_base_root import *
from collections import deque
@lru_cache(maxsize=200000)
def letter_masks(i,r,k,b,t):
 d=designs()[i];d['transport_round']=r;aa=atlas_for(d,k,b,t);m=[0]*27
 for slot,x in enumerate(aa):
  a=slot//3 if i%2==0 else slot%27
  if a<27:m[a]|=1<<x
 return tuple(m)
def key_s3(d,k,ct,es=None,certificate=False):
 es=edges()if es is None else es;rr,dom=keyroot(d,k,ct)
 if rr['status']=='REJECTS':return dict(status='REJECTS',base=rr),dom
 initial=dom.copy();pairs={};unary=[];i=d['index'];r=d['transport_round']
 for eid,(c,v)in enumerate(es):
  b,t=c;bb,tt=v;g,h=ct[b][t],ct[bb][tt];a=letter_masks(i,r,k,b,t);z=letter_masks(i,r,k,bb,tt)
  if g==h:
   mask=0
   for x,y in zip(a,z):mask|=x&y
   dom[g]&=mask;unary.append(dict(edge=eid,glyph=g,mask=hex(mask)))
   if not dom[g]:return dict(status='REJECTS',reason='SELF_GLYPH_EQUALITY',edge=eid,cells=[c,v],glyph=g,domain_before=hex(initial[g]),allowed=hex(mask)),dom
   continue
  if g>h:g,h=h,g;a,z=z,a
  pair=pairs.setdefault((g,h),dict(rows=[FULL]*83,edges=[]));pair['edges'].append(eid)
  rows=[0]*83
  for aa,zz in zip(a,z):
   while aa:
    bit=aa&-aa;aa-=bit;x=bit.bit_length()-1;rows[x]=zz&~bit
  pair['rows']=[x&y for x,y in zip(pair['rows'],rows)]
  if not any(pair['rows']):return dict(status='REJECTS',reason='CLAUSE_PAIR_GLYPH_CONFLICT',glyphs=[g,h],edges=pair['edges'],cells=[es[e]for e in pair['edges']]),dom
 neighbors=collections.defaultdict(list)
 for p in pairs:
  for g in p:neighbors[g].append(p)
 todo=deque(pairs);queued=set(pairs);trace=[];steps=0
 while todo:
  p=todo.popleft();queued.remove(p);g,h=p;row=pairs[p]['rows'];oldg,oldh=dom[g],dom[h];ng=0;nh=0;bits=oldg
  while bits:
   bit=bits&-bits;bits-=bit;x=bit.bit_length()-1;supported=row[x]&oldh
   if supported:ng|=bit;nh|=supported
  steps+=1
  if ng!=oldg or nh!=oldh:
   if certificate:trace.append(dict(glyphs=p,old=[hex(oldg),hex(oldh)],new=[hex(ng),hex(nh)],edges=pairs[p]['edges']))
   dom[g]=ng;dom[h]=nh
   if not ng or not nh:return dict(status='REJECTS',reason='ARC_EMPTY_DOMAIN',glyphs=p,edges=pairs[p]['edges'],cells=[es[e]for e in pairs[p]['edges']],steps=steps,trace=trace if certificate else None),dom
   for z,old,new in [(g,oldg,ng),(h,oldh,nh)]:
    if old!=new:
     for q in neighbors[z]:
      if q not in queued:todo.append(q);queued.add(q)
 m,bad=matching(dom)
 if m is None:return dict(status='REJECTS',reason='HALL_AFTER_S3',unmatched=bad,domains={str(g):hex(v)for g,v in dom.items()},steps=steps),dom
 return dict(status='SURVIVES',steps=steps,pairs=len(pairs),min_domain=min(x.bit_count()for x in dom.values())),dom

def root(d,ct,cap=300,all_keys=True,certificate=False,es=None):
 tick=time.monotonic();rs=[]
 for k in d['orientation_keys']:
  if time.monotonic()-tick>=cap:return dict(status='UNKNOWN',seconds=time.monotonic()-tick,keys=rs)
  x,_=key_s3(d,k,ct,es,certificate);rs.append(dict(key=k,**x))
  if x['status']=='SURVIVES'and not all_keys:break
 return dict(status='SURVIVES'if any(x['status']=='SURVIVES'for x in rs)else'REJECTS',seconds=time.monotonic()-tick,keys=rs)
if __name__=='__main__':
 s=read(sys.argv[1]);write(sys.argv[2],root(s['host'],s['ct'],float(sys.argv[3]),certificate=True))

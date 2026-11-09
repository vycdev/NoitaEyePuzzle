"""Sound necessary atlas-image/Hall root; no plaintext search or Eye load."""
from ac1217_models import *
FULL=(1<<83)-1
@lru_cache(None)
def reachable(law,n):
 d=next(x for x in read(R/'HYBRIDS1217.json')['hosts']if x['law']==law);ss={0}
 for _ in range(n):ss={advance(d,s,a)for s in ss for a in range(27)}
 return tuple(sorted(ss))
@lru_cache(maxsize=100000)
def image(i,law,k,n):
 d=dict(index=i,law=law);aa=atlas(i,k,n);mask=0
 for s in reachable(law,n):
  q=context(d,s)
  for a in range(27):mask|=1<<aa[3*a+q if i%2==0 else a+27*q]
 return mask
defs(ROOT/'scripts/m108_1216_root.py',{'matching'},globals())
def keyroot(d,key,ct):
 dom={g:FULL for row in ct for g in row}
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   prev=dom[g];im=image(d['index'],d['law'],key,local(b,t));dom[g]&=im
   if not dom[g]:return dict(status='REJECTS',key=key,constraint='EMPTY_INVERSE_NAME_INTERSECTION',body=b,cell=t,glyph=g,previous_domain_hex=hex(prev),occupied_image_hex=hex(im)),dom
 m,bad=matching(dom)
 if m is None:return dict(status='REJECTS',key=key,constraint='HALL_MATCHING_FAILURE',first_unmatched_glyph=bad,domain_sizes={str(g):v.bit_count()for g,v in dom.items()}),dom
 return dict(status='SURVIVES',key=key,inverse_name_matching=m,minimum_domain_size=min(v.bit_count()for v in dom.values())),dom
def root(d,ct,all_keys=False):
 disk('root:'+d['name']);tick=time.monotonic();rows=[]
 for key in d['orientation_keys']:
  r,_=keyroot(d,key,ct);rows.append(r)
  if r['status']=='SURVIVES'and not all_keys:break
 ok=any(r['status']=='SURVIVES'for r in rows)
 return dict(status='SURVIVES'if ok else'REJECTS',seconds=time.monotonic()-tick,keys_tested=len(rows),rows=rows,complete_exclusion=not ok)
def load_packets():
 out=[];f=read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json');ep=Path(f['Eye']['packet_source']);assert pin(ep)['sha256']==f['Eye']['expected_sha256'];x=read(ep);out.append(('Eye',x.get('ct',x.get('ciphertext'))))
 old=ROOT/'results/pfxsplit_1209_20261108'
 for d in ('PFXWORD7','PFXCOUNT7'):
  for i in range(4):
   name=f'Eye_{d}_parent{i}';p=read(old/f'SEAL_{name}.json')['input'];source=ROOT/p['path']
   if not source.exists():source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/p['path']
   assert(pin(source)['sha256'],pin(source)['bytes'])==(p['sha256'],p['bytes']);out.append((name,read(source)['ct']))
 assert all(list(map(len,ct))==L for _,ct in out);return out

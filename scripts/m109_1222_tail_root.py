"""Owned1219 necessary puzzle filter with dynamic-state/copy relations.

The fixed S2-window precheck is replaced by whole, unmodified core751 clauses
that pass the frozen exact-bijection assertion. No S2 Eye window is inspected.
Arc/Hall survival is a relaxation, not a legal decoding or a map witness.
"""
from m109_1222_tail_models import *
from m109_1222_tail_sources import source_packet,book,COPIES,geometry,eligible
defs(ROOT/'scripts/ic1219_root.py',{'hall'},globals())
@lru_cache(None)
def qs(n):
 ss={0}
 for _ in range(min(n,2)):ss={3*(a%3)+s//3 for s in ss for a in range(27)}
 return tuple(sorted({(s//3+2*(s%3)+(s%3)**2)%3 for s in ss}))
@lru_cache(None)
def sites(kind,key,b,t,a,q):
 z=atlas(10,key,local(b,t))[3*a+q]
 return frozenset(transport(kind,ALIGN[b],h)[z]for h in range(49))if t>=49 else frozenset([z])
@lru_cache(None)
def occupied(kind,key,b,t):return frozenset().union(*(sites(kind,key,b,t,a,q)for a in range(27)for q in qs(local(b,t))))
@lru_cache(None)
def relation(kind,key,b,t,c,u,common):
 forward=[0]*83;back=[0]*83
 for a in range(27):
  for q in qs(local(b,t)):
   for r in qs(local(c,u)):
    if common and q!=r:continue
    aa=sites(kind,key,b,t,a,q);bb=sites(kind,key,c,u,a,r);ma=sum(1<<x for x in aa);mb=sum(1<<y for y in bb)
    for x in aa:forward[x]|=mb
    for y in bb:back[y]|=ma
 return tuple(forward),tuple(back)
def copy_precheck(ct,copies):
 for b,t,c,u,n in copies:
  ff={};bb={}
  for off,(g,h)in enumerate(zip(ct[b][t:t+n],ct[c][u:u+n])):
   if(g in ff and ff[g][0]!=h)or(h in bb and bb[h][0]!=g):
    old=ff[g]if g in ff and ff[g][0]!=h else bb[h]
    return dict(constraint='COPY_NOT_ISOMORPHIC',cells=[[b,t+old[1]],[b,t+off],[c,u+old[1]],[c,u+off]])
   ff[g]=(h,off);bb[h]=(g,off)
 return None
def keyroot(d,key,ct,copies=(),return_domains=False):
 dom={g:set(range(83))for row in ct for g in row};seen={}
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   im=occupied(d['transport'],key,b,t);dom[g].intersection_update(im)
   if not dom[g]:return dict(status='REJECTS',key=key,constraint='UNARY_EMPTY_NAME',cell=[b,t],glyph=g,first_occurrence=seen.get(g),first_contradicted_cell_pair=[seen.get(g),[b,t]],previous_occurrences=[x for x in seen.get(('all',g),[])]),dom
   seen.setdefault(g,[b,t]);seen.setdefault(('all',g),[]).append([b,t])
 # Same plaintext passage implies same current letter. Away from resets,
 # after two copied letters its two-letter context is also equal. Prefix
 # digest values are relaxed independently; no false equality is imposed.
 arcs=[]
 for b,t,c,u,n in copies:
  for off in range(n):
   v,w=t+off,u+off;common=off>=2 and local(b,v)>=2 and local(c,w)>=2
   fw,bw=relation(d['transport'],key,b,v,c,w,common);arcs.append((ct[b][v],ct[c][w],fw,bw,[b,v],[c,w]))
 changed=True;passes=0
 while changed:
  changed=False;passes+=1
  masks={g:sum(1<<z for z in zz)for g,zz in dom.items()}
  for g,h,fw,bw,pair,other in arcs:
   aa=dom[g];bb=dom[h]
   if g==h:na={z for z in aa if(fw[z]>>z)&1};nb=na
   else:na={z for z in aa if fw[z]&masks[h]};nb={z for z in bb if bw[z]&masks[g]}
   if not na or not nb:return dict(status='REJECTS',key=key,constraint='COPY_SOURCE_PAIR_EMPTY',first_contradicted_cell_pair=[pair,other],glyphs=[g,h],arc_passes=passes),dom
   if na!=aa or nb!=bb:dom[g]=na;dom[h]=nb;masks[g]=sum(1<<z for z in na);masks[h]=sum(1<<z for z in nb);changed=True
 names,bad=hall(dom)
 if names is None:return dict(status='REJECTS',key=key,constraint='HALL_NAME_FAILURE',witness=bad),dom
 return dict(status='SURVIVES',key=key,min_domain=min(map(len,dom.values())),arc_passes=passes),dom
def root(d,ct,copies=(),require_iso=False):
 tick=time.monotonic()
 if require_iso:
  bad=copy_precheck(ct,copies)
  if bad:return dict(status='REJECTS',seconds=time.monotonic()-tick,keys_tested=0,rows=[bad],complete_exclusion=True)
 rows=[]
 for k in d['orientation_keys']:
  r,_=keyroot(d,k,ct,copies);rows.append(r)
  if r['status']=='SURVIVES':break
 ok=any(x['status']=='SURVIVES'for x in rows)
 return dict(status='SURVIVES'if ok else'REJECTS',seconds=time.monotonic()-tick,keys_tested=len(rows),rows=rows,complete_exclusion=not ok)

"""Exact canonical projected-crib enumeration, skipping identical future states.

For a fixed chosen string prefix and identical remaining line domains, the set
and order of future string tuples is identical. The first such state has the
lexicographically first positional representative; later repeats add no crib.
This changes neither the tree counter nor the consumer.
"""
from fw1009_common import *
from fw1009_tree import census,supported,prefix as original_prefix

def projected_prefix(rows,cap,shape):
 stats=census(rows,shape)
 if not stats['total']:return [],stats,0
 # The task's source cells have only cross-passage tuples. Keep the original
 # implementation for any other tier mixture rather than changing tier order.
 if stats['A']or stats['B']:return original_prefix(rows,cap,shape)
 n,support=supported(rows,shape=shape);lookup={r['line']:r for r in rows};domains=[frozenset(support.get(b,()))for b in range(9)];compat={};memo=[set()for _ in range(10)];seen=set();out=[];visited=0
 forks={(i,j):f for i,j,f in TREE}
 def next_domain(b,c,row):
  f=forks[b,c];sig=(c,f,row['text'][:f+1])
  if sig not in compat:compat[sig]=frozenset(k for k in domains[c]if lookup[k]['text'][:f]==row['text'][:f]and lookup[k]['text'][f]!=row['text'][f])
  return compat[sig]
 def grow(b,ds,chosen,strings,runos):
  nonlocal visited
  state=(strings,tuple(ds[b:]),next(iter(runos))if len(runos)==1 else None)
  if state in memo[b]:return
  memo[b].add(state)
  if b==9:
   visited+=1
   if len(runos)>1 and strings not in seen:
    seen.add(strings);out.append(dict(id='C:'+':'.join(map(str,chosen)),tier='C',lines=chosen,runos=[lookup[k]['runo']for k in chosen],prefixes=list(strings)))
   return
  for line in sorted(ds[b]):
   row=lookup[line];nd=ds.copy();ok=True
   for c in range(b+1,9):
    nd[c]=ds[c]&next_domain(b,c,row)
    if not nd[c]:ok=False;break
   if ok:grow(b+1,nd,chosen+[line],strings+(row['text'][:shape[b]],),runos|{row['runo']})
   if len(out)>=cap:return
 grow(0,domains,[],(),set());return out,stats,visited

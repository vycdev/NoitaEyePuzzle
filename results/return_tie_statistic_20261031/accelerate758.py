# Applied only before the first fresh block: same exact component arithmetic.
import pathlib
p=pathlib.Path(__file__).with_name('common758.py');s=p.read_text();start=s.index('def forced_flags(');end=s.index('def features(',start)
s=s[:start]+'''POINT={OFF[i]+t:(i,t)for i,n in enumerate(L)for t in range(n)}
def forced_flags(u,ra,rb,members=None):
 if ra==rb:return 0,0
 if members is None:members={u.root(g[0]):g for g in u.groups()}
 by=collections.defaultdict(dict)
 for r in(ra,rb):
  for x in members[r]:
   i,t=POINT[x];by[i][t]=r
 near=triple=False
 for ts in by.values():
  for t,r in ts.items():
   near|=any(t+d in ts and r!=ts[t+d]for d in(1,2))
   triple|=t+1 in ts and t+2 in ts and len({r,ts.get(t+1),ts.get(t+2)})>1
 return int(near),int(triple)
''' + s[end:]
s=s.replace("es=edges(H);u=graph(es,True);mapn={x for e in es for x in e};cache={}","es=edges(H);u=graph(es,True);mapn={x for e in es for x in e};cache={};members={u.root(g[0]):g for g in u.groups()}")
s=s.replace('cache[rr]=forced_flags(u,*rr)','cache[rr]=forced_flags(u,*rr,members=members)');p.write_text(s)

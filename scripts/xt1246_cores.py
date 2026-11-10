"""Post-root proof decomposition using frozen coordinates, not a new Eye call."""
from xt1246_laws import *
def main():
 clock('postroot_core_decomposition');s=laws()['S3'];diff=load(G/'pins/SKELETON_DIFF1242.json');rows=[]
 witness=load(R/'U_CONFLICT1246.json');assert witness['observed_glyphs_64_66']==[73,21]
 for coords in diff['selected_extra']:
  d=DSU()
  for row in s['classes']:
   for c in row[1:]:d.join(row[0],c,'S3 source class')
  b,t,c,u,n=coords
  for off in range(n):d.join((b,t+off),(c,u+off),dict(window=coords,offset=off))
  triple=d.find((7,64))==d.find((7,65))==d.find((7,66));paths=[]
  if triple:
   for start,end in [((7,64),(7,65)),((7,65),(7,66))]:
    todo=collections.deque([start]);prev={start:None}
    while todo:
     x=todo.popleft()
     if x==end:break
     for y,why in d.adj[x]:
      if y not in prev:prev[y]=(x,why);todo.append(y)
    x=end;path=[]
    while x!=start:y,why=prev[x];path.append(dict(left=y,right=x,reason=why));x=y
    paths.append(path[::-1])
  rows.append(dict(extra_window=coords,forces_already_certified_triple=triple,paths=paths,status='EXACT_CONFLICT_WITH_S3'if triple else'NOT_DECIDED_BY_THIS_WITNESS'))
 dump('EXTRA_WINDOW_CORES1246',dict(utc=utc(),rows=rows,conflicting=sum(r['forces_already_certified_triple']for r in rows),scope='Posthoc logical decomposition of the already sealed Stage2 U certificate. Uses source-coordinate metadata and retained glyph73!=21 receipt only; no Eye packet read/hash/fit or new target root. All27fixedactions involutive. No negative claim for windows not decided by this particular triple witness; combinations may conflict.',source=pin(__file__),witness=pin(R/'U_CONFLICT1246.json')))
if __name__=='__main__':main()

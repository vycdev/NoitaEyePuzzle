import collections,json,pathlib
import step202_counter as d
import step202_direct as independent
p=[i*3%83 for i in range(23)]+[3,6,9,12,15,18,21];a=[(i*19+7)%83 for i in range(105)];a[20:50]=p;a[60:90]=[(x+30)%83 for x in p];a[19]=a[50]=0;a[59]=a[90]=31
out=[]
for kind,bridge in [('wholly',None),('partly',p[2:28]),('fully',p)]:
 b=[a]+([] if bridge is None else [[(x+55)%83 for x in bridge]]);cuts=d.cuts_for(b);adj=collections.defaultdict(set);arrows=[]
 if bridge is not None:
  arrows=independent.direct(b[0],b[1],cuts[0],cuts[1])
  for i,j,n,_,_ in arrows:
   for k in range(n):adj[(0,i+k)].add((1,j+k));adj[(1,j+k)].add((0,i+k))
 bits=[]
 for k in range(30):
  start=(0,20+k);target=(0,60+k);visited={start};stack=[start]
  while stack:
   x=stack.pop()
   for y in adj[x]-visited:visited.add(y);stack.append(y)
  bits.append(int(target in visited))
 w=next(x for x in d.fast_scan(b,cuts) if x[1:4]==(40,20,60));assert sum(bits)==w[7];out.append({'class':kind,'window':w,'arrows':[list(x) for x in arrows],'linked_offsets':[i for i,v in enumerate(bits) if v],'unlinked_offsets':[i for i,v in enumerate(bits) if not v]})
pathlib.Path('results/self_window_complete_screen_20261029/GRAPH_CERTIFICATES.json').write_text(json.dumps({'construction':'p=3*i mod 83 for i=0..22, followed by 3,6,9,12,15,18,21; body0 at 20 is p, at 60 p+30 mod 83; conflict flanks (0,31) on both ends; bridge p[2:28]+55 or p+55 mod 83','cases':out},indent=2)+'\n')

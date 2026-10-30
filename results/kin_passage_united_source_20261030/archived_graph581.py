"""Independent scorer: lag clocks, passage graph, six frozen floors."""
import itertools,collections,os,pathlib,subprocess
NAMES=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
FLOORS=(18,13,4,69,119,25)
EXEMPT={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def score(q):
 s=q['S']; h=q['H']; lag=[0]*64; opportunities=[0]*64
 for i,j in itertools.combinations(range(9),2):
  a,b=s[i],s[j]; d=next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if d==0: continue
  for k in range(1,65):
   if d+k>=min(len(a),len(b)):break
   opportunities[k-1]+=1;lag[k-1]+=a[d+k]==b[d+k]
 s2=sum(lag[:32]); e8=sum(lag[:8])/s2 if s2 else None
 maps=[dict(x['arrows']) for x in h]; adjacency=collections.defaultdict(list); offsets=collections.defaultdict(set); edges=[]
 def extra(x):return (x['i'],x['j'],x['start'],x['other_start'],x['length']) not in EXEMPT
 for n,x in enumerate(h):
  f=maps[n]; offsets[x['i'],x['j']].add(x['offset'])
  for e in [(x['i'],x['j'],x['start'],x['end'],x['offset'],f,2*n),(x['j'],x['i'],x['other_start'],x['other_end'],-x['offset'],{v:k for k,v in f.items()},2*n+1)]:adjacency[e[0]].append(e);edges.append(e)
 noncommuting=0
 for i,f in enumerate(maps):
  for j in range(i):
   g=maps[j]
   if not(extra(h[i]) or extra(h[j])):continue
   for a in f.keys() & g.keys():
    if g[a] in f and f[a] in g and f[g[a]]!=g[f[a]]:noncommuting+=1
 best=bad=0
 for e in edges:
  a,b,lo,hi,off,f,_=e
  for z in adjacency[b]:
   if z[1]==a:continue
   for w in adjacency[z[1]]:
    if w[1]!=a or off+z[4]+w[4]!=0:continue
    l=max(lo,z[2]-off,w[2]-off-z[4]);r=min(hi,z[3]-off,w[3]-off-z[4])
    if l>=r:continue
    v=[w[5][z[5][f[x]]]==x for x in set(s[a][l:r])];bad+=v.count(False)
    if all(v):best=max(best,len(v))
 closures=0;nodes=0;unknown=False
 def walk(root,at,seen,delta,lo,hi,first,last,depth):
  nonlocal closures,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adjacency[at]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-delta);r=min(hi,e[3]-delta)
   if l>=r:continue
   if e[1]==root:
    if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):closures+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:walk(root,e[1],seen|{e[1]},delta+e[4],l,r,first,e[6],depth+1)
   if unknown or closures>=70:return
 if os.environ.get('KIN581_REFERENCE_CLOSURES')=='1':
  for root in range(len(s)):
   for e in adjacency[root]:
    if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
    if unknown or closures>=70:break
   if unknown or closures>=70:break
  status='UNKNOWN' if unknown else 'AT_LEAST' if closures>=70 else 'EXACT'
 else:
  data=f'{len(s)} {len(h)}\n'+''.join(' '.join(str(x[k]) for k in ('i','j','start','end','other_start','other_end','offset'))+'\n' for x in h)
  out=subprocess.run([str(pathlib.Path(__file__).parent/'generated/closures581')],input=data,text=True,capture_output=True,check=True).stdout.split()
  closures,nodes,status=int(out[0]),int(out[1]),out[2]
 values=[len(h),sum(extra(x) for x in h),max(map(len,offsets.values()),default=0),closures,noncommuting,best]
 hits={name:(None if name=='closures' and (status=='UNKNOWN' or (status=='AT_LEAST' and v<f)) else v>=f and (name!='triangle_agreements' or bad==0)) for name,v,f in zip(NAMES,values,FLOORS)}
 joint=False if False in hits.values() else None if None in hits.values() else True
 return dict(S2=s2,E8=e8,lag_counts=lag,opportunities=opportunities,occupancy=[sum(lag[a:b]) for a,b in [(0,4),(4,8),(8,16)]],hits=hits,joint=joint,graph=dict(zip(NAMES,values))|{'closure_status':status,'triangle_failures':bad})

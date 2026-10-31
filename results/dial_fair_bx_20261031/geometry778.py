"""Independent source-equality closure and guaranteed-run arithmetic."""
from base778 import *
import independent778 as I
class Partition:
 def __init__(self):self.p=list(range(1027))
 def root(self,a):
  while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def tie(self,a,b):
  a,b=self.root(a),self.root(b)
  if a!=b:self.p[b]=a
 def ids(self):return[self.root(a)for a in range(1027)]
def build(w,back=3,omit=frozenset(),full=False):
 # Written759 base-first/site-neighbour rule; source groups reconstructed from
 # the three named receipts plus synthetic prefix-tree lengths supplied by766.
 base=[]
 for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
  ps=[OFF[x['body']]+x['position']for x in group];base.extend((ps[0],p)for p in ps[1:])
 extra=I.additions(back)
 if full:
  extra=[(OFF[i]+s-k,OFF[j]+s+d-k)for i,j,d,s,e in I.WINDOWS for k in range(1,back+1)]
 base+=extra
 for i,j,f in S.TREE:base.extend((OFF[i]+t,OFF[j]+t)for t in range(f))
 def close(sites):
  u=Partition()
  for a,b in base:u.tie(a,b)
  for i,j,t in sites:u.tie(OFF[i]+t,OFF[j]+t)
  return u
 def admissible(u):
  ids=u.ids()
  for i,j,f in S.TREE:
   if ids[OFF[i]+f]==ids[OFF[j]+f]:return False
   run=0
   for t in range(f+1,min(L[i],L[j])):
    run=run+1 if ids[OFF[i]+t]==ids[OFF[j]+t]else 0
    if run>=24:return False
  return True
 sites=read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites'];fork={(i,j):f for i,j,f in S.TREE}
 wanted=sorted({(i,j,t)for i,j,z in sites for t in range(max(fork[i,j]+1,z-w),min(L[i],L[j],z+w+1))})
 selected=[]
 for tie in [tuple(s)for s in sites]+[s for s in wanted if list(s)not in sites]:
  if tie in omit:continue
  if admissible(close(selected+[tie])):selected.append(tie)
 u=close(selected);ids=u.ids();sizes=list(collections.Counter(ids).values())
 return dict(ids=ids,sites=selected,realized=len(selected),wanted=len(wanted),largest_source=max(sizes))
def forced(ids,settle):
 wins=[];cut=[0]*9
 for i,j,f in S.TREE:cut[j]=max(cut[j],f)
 for i,j in itertools.combinations(range(9),2):
  for d in range(1-L[i],L[j]):
   start=None;lo=max(cut[i],cut[j]-d,0,-d);hi=min(L[i],L[j]-d)
   for t in range(lo,hi+1):
    equal=t<hi and ids[OFF[i]+t]==ids[OFF[j]+t+d]
    if equal and start is None:start=t
    if not equal and start is not None:
     if t-start-settle>=24:wins.append((i,j,d,start+settle,t))
     start=None
 return wins
def stats(wins,p):
 sizes=list(map(len,I.components(wins)));bins=[0]*5
 for i,j,f in S.TREE:
  for g in range(1,min(65,min(L[i],L[j])-f)):
   if p['ids'][OFF[i]+f+g]==p['ids'][OFF[j]+f+g]:bins[0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4]+=1
 return dict(R=sum(sizes),J=len(sizes),M=len(wins),windows=len(wins),passages_floor=len(wins),closures_m=I.cycles(wins),largest=max(sizes,default=1),histogram=dict(collections.Counter(sizes)),largest_source=p['largest_source'],realized=p['realized'],wanted=p['wanted'],tie_bins=bins,window_list=wins)
def run():
 clock('stage1_arithmetic_before');out={};dif=[];old=read(P775/'ARITHMETIC.json')['cells']
 for variant,b,w in [('BX',0,2),('FULL',3,2),('BX',3,2),('BX',3,1)]:
  p=build(w,b,full=variant=='FULL')
  for settle in [0,3]:
   tag=f'{variant}/back{b}/w{w}/settle{settle}';z=stats(forced(p['ids'],settle),p);out[tag]=z
   for f,v in z.items():
    if canon(v)!=canon(old[tag][f]):dif.append(dict(cell=tag,field=f,ours=v,saved=old[tag][f]))
 save('ARITHMETIC_REBUILD.json',dict(cells=out,discrepancies=dif,independent_partition_and_interval_graph=True))
 bridges={};centres=[54,57,63,71]
 for w in [1,2]:
  for mode in ['all','remove_exact_sites','remove_site_families']:
   omit=frozenset((7,8,t)for c in centres for t in ([c]if mode=='remove_exact_sites'else range(c-w,c+w+1)))if mode!='all'else frozenset()
   p=build(w,3,omit);wins=forced(p['ids'],3);bridges[f'w{w}/{mode}']=dict(removed=sorted(omit),**stats(wins,p))
 save('PLANNED_BRIDGES.json',dict(cells=bridges,classification='DESCRIPTIVE',weight=0,interpretation='These are guaranteed source-class ties and settled output windows, not observed detector overhangs. Removing a central raw site or its width-neighbour family is explicitly distinguished.'))
 checkpoint('stage1_arithmetic',differences=len(dif));return dict(differences=len(dif))

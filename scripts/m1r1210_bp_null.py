"""Parent controls with copy/border/opening and histogram preservation."""
from m1r1210_bp_common import *
import copy, ctypes, numpy as np
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/cm1164_inputs.py',{'pattern'},globals())
def parent_null(parent,seed):
 hits=independent_detect(parent);fixed=[set(range(max(opening(min(i,j),max(i,j)) for j in range(9) if j!=i)+1)) for i in range(9)]
 for i in range(9):fixed[i].update(range(49))
 for h in hits:
  for b,s in ((h['i'],h['s']),(h['j'],h['u'])):fixed[b].update(range(max(0,s-1),min(len(parent[b]),s+h['n']+1)))
 runs=[]
 for i,row in enumerate(parent):
  p=0
  while p<len(row):
   if p in fixed[i]:p+=1;continue
   end=p+1
   while end<len(row) and end not in fixed[i]:end+=1
   if end-p>=5:runs.append((i,p,end))
   p=end
 rng=random.Random(seed);old=pattern(sum(parent,[]));rejections=collections.Counter();doubles=sum(a==b for row in parent for a,b in zip(row,row[1:]))
 for trial in range(10000):
  ct=copy.deepcopy(parent)
  for b,s,t in runs:
   blocks=[parent[b][p:min(p+4,t)] for p in range(s,t,4)];rng.shuffle(blocks);ct[b][s:t]=sum(blocks,[])
  changes=sum(a!=b for a,b in zip(sum(parent,[]),sum(ct,[])));nd=sum(a==b for row in ct for a,b in zip(row,row[1:]))
  reason='double' if nd>(doubles+2 if doubles else 0) else 'too_few_changes' if changes<30 else 'unchanged_or_rename' if pattern(sum(ct,[]))==old else None
  if reason:rejections[reason]+=1;continue
  checks=dict(lengths=list(map(len,ct))==L,histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(ct,parent)),fixed=all(ct[b][t]==parent[b][t] for b in range(9) for t in fixed[b]),forks=all(lcp(ct[i],ct[j])==lcp(parent[i],parent[j]) for i,j in itertools.combinations(range(9),2)),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==[a==b for a,b in zip(parent[0][:49],parent[1][:49])],isomorphs=all(pattern(ct[h['i']][h['s']:h['t']])==pattern(ct[h['j']][h['u']:h['v']]) for h in hits),not_common_renaming=pattern(sum(ct,[]))!=old,double_bound=nd<=(doubles+2 if doubles else 0))
  assert all(checks.values());return dict(status='PASS',ciphertext=ct,certificate=dict(seed=seed,trial=trial,checks=checks,changes=changes,detected_windows=len(hits),runs=runs,parent_doubles=doubles,null_doubles=nd,rejections=dict(rejections),law='Strict1084 fourcell block shuffle, detected spans/borders/openings/first49 locked. No outcome-conditioned filter. For synthetic parents already containing doubles, permit at most parent+2; Eye parents with no doubles retain strict nodoubles.'))
 return dict(status='CAPPED',reason='Frozen10000constructiveattempts exhausted',seed=seed,rejections=dict(rejections),runs=runs)
if __name__=='__main__':
 if sys.argv[1]=='build':os.execv('/usr/bin/clang++',['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/m1r1210_bp_nullnative.cpp'),'-o',str(G/'independent.dylib')])
 x=read(sys.argv[1]);a=parent_null(x['parent'],x['seed']);b=parent_null(x['parent'],x['seed']);assert a==b;write(sys.argv[2],a|dict(seed_replayed=True))

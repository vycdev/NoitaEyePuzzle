"""Text-only aligned-run census. No ciphertext or observed yield enters it."""
import numpy as np

# lag, backward depth, full run length, prior8/16/32, gap, prior run length,
# pair index, current run start, fork, position, original bin.
def census(pt,tree,history_blind=False,cap=None):
 rows=[]
 for pair,(a,b,f) in enumerate(tree):
  eq=np.array([pt[a][f+t]==pt[b][f+t] for t in range(65)],dtype=np.int8)
  eq[0]=0; starts={};lengths={};prior={};runstart=0;depth=0;last=0
  for lag in range(1,65):
   if eq[lag]:
    if not eq[lag-1]:
     runstart=lag;end=lag
     while end<64 and eq[end+1]:end+=1
     lengths[runstart]=end-runstart+1
    depth+=1;start=runstart;length=lengths[start]
   else:depth=0;start=lag;length=0
   past=eq[max(1,start-32):start]
   hs=[int(past[-w:].sum()) for w in (8,16,32)]
   js=np.flatnonzero(eq[1:start])+1
   if len(js):
    end=int(js[-1]);g=start-end-1;pr=1
    while end-pr>=1 and eq[end-pr]:pr+=1
   else:g=64;pr=0
   if history_blind:hs=[0,0,0];g=64;pr=0
   if cap is not None:depth=min(depth,cap);length=min(length,cap)
   bi=next(i for i,e in enumerate((4,8,16,32,64)) if lag<=e)
   rows.append([lag,depth,length,*hs,g,pr,pair,start,f,f+lag,bi])
 return np.array(rows,dtype=np.int16)

def outcomes(S,tree):
 return np.array([int(S[a][f+t]==S[b][f+t]) for a,b,f in tree for t in range(1,65)],dtype=np.int8)

def bins_from_slots(y,x):return [int(y[x[:,12]==b].sum()) for b in range(5)]

#!/usr/bin/env python3
"""Check minimal serialized local witnesses and their complete passing-window recounts."""
import json
import study
R=study.R;G=study.G
w=json.loads((G/'minimal_witnesses.json').read_text());N=0
for tag,z in w.items():
 i,j,x,y,n,ar=z['span'];prefix=z['prefix_certificate'];c=study.prior(prefix);pair=study.lcp(prefix[i],prefix[j]);delta=z['diagonal'];assert y-x==delta
 for mode,d in z['diagonals'].items():
  cuts=[c[i],c[j]] if mode=='0' else [pair,pair];assert d['cuts']==cuts
  A=d['a'];B=d['b'];assert len(A)==len(B);start=d['start'];windows=[]
  for u in range(len(A)):
   for length in range(24,len(A)-u+1):
    a=A[u:u+length];b=B[u:u+length]
    if not study.valid(a,b):break
    if study.quality(a,b,24,4,3):windows.append([start+u,start+u+delta,length])
  assert windows==d['passing_windows'];N+=len(windows)
  if start<=x and x+n<=start+len(A):
   aa=A[x-start:x-start+n];bb=B[x-start:x-start+n];assert ar==[list(t) for t in sorted(set(zip(aa,bb)))]
study.dump(R/'WITNESS_AUDIT.json',{'witness_types':len(w),'diagonals':2*len(w),'passing_windows_checked':N,'prefix_cuts_and_arrows_equal':True})

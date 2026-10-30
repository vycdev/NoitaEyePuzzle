"""Independent direct audits of omission opportunities and fixed masks."""
import json,sys,hashlib
from collections import Counter
from itertools import combinations
from fractions import Fraction
from pathlib import Path
O=(24,24,24,5,9,5,20,20,20)
def check(cipher,vector):
 count=0;context_empty=[0]*10;pair_empty=[0]*10
 with open(cipher) as f,open(vector) as g:
  for sl,vl in zip(f,g,strict=True):
   p=json.loads(sl);row=json.loads(vl)['payload'];S=p['S'];assert row['id']==p['id'];H=row['original']['windows']
   for vi,v in enumerate(row['original']['views']):
    drop=vi-1;chosen=[i for i in range(9) if i!=drop];hits=[0]*15;opp=[0]*15
    edges=[1,2,3,4,5,6,7,8,16,24,32,48,64,96]
    for i,j in combinations(chosen,2):
     n=min(len(S[i]),len(S[j]));d=next((t for t in range(n) if S[i][t]!=S[j][t]),n)
     for lag in range(1,n-d):
      k=next((k for k,e in enumerate(edges) if lag<=e),14);opp[k]+=1;hits[k]+=S[i][d+lag]==S[j][d+lag]
    pstats=v['sufficient']['P'];assert pstats['lag_hits']==hits and pstats['lag_opportunities']==opp
    if not sum(opp):pair_empty[vi]+=1
    co=ce=0
    for i in chosen:
     s=S[i]
     for a in range(O[i],len(s)-3):
      for b in range(a+1,len(s)-3):
       if s[a:a+3]==s[b:b+3]:co+=1;ce+=s[a+3]==s[b+3]
    assert v['sufficient']['S']['context']==[co,ce]
    if not co:context_empty[vi]+=1
    triples=v['sufficient']['T']['triples']
    if drop in (0,1,2):assert not triples[0]
    if drop in (6,7,8):assert not triples[1]
    masks=[set(range(n)) for n in O]
    for i,j,a,b,c,d in H:masks[i].update(range(a,b));masks[j].update(range(c,d))
    counts=Counter(S[i][t] for i in chosen for t in range(len(S[i])) if t not in masks[i]);N=sum(counts.values());expected=Fraction(83*sum(x*x for x in counts.values())-N*N,N) if N else Fraction(0)
    assert v['values'][165]==[expected.numerator,expected.denominator]
    assert v['sufficient']['C']['cuts']==row['original']['cuts']
    assert v['sufficient']['C']['windows']==H
    count+=1
 return {'views':count,'pair_no_opportunity_by_view':pair_empty,'context_no_opportunity_by_view':context_empty,'status':'PASS'}
if __name__=='__main__':
 result=check(sys.argv[1],sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

#!/usr/bin/env python3
import collections,itertools,json,math,sys
from fractions import Fraction as Q
from pathlib import Path
C=Q(15673386,10**9)
def weight(n,k,mask,cats):
 g=n-3; p=Q(math.comb(min(3,g),k),math.factorial(3)*math.factorial(g)*math.comb(3,k)*math.comb(g,k))*C**k*(1-C)**(min(3,g)-k)
 probs=[Q(2,n)*(1-C)/2,Q(2,n)*(1-C)/(g-1),Q(1,n)*C*(Q(1,g)+Q(1,3))]
 inside=g*probs[2];outside=1-3*probs[2]
 for i,cat in enumerate(cats):p*=probs[cat]/(outside if mask>>i&1 else inside)
 return p
n=int(sys.argv[1]); cells=collections.defaultdict(Q); counts=0
for line in Path(sys.argv[2]).read_text().splitlines():
 q,src,typ,count=line.split();k=int(typ[0]);mask=int(typ[1]);cats=list(map(int,typ[2:]));count=int(count); counts+=count
 cells[(q,int(src))]+=count*weight(n,k,mask,cats)/54
expected=304560 if n==5 else 390168576
assert counts==expected and sum(cells.values(),Q())==1
qmass=collections.defaultdict(Q)
for (q,s),p in cells.items():qmass[q]+=p
assert len(qmass)>0
bayes=sum((max(p for (q2,s),p in cells.items() if q2==q) for q in qmass),Q())
data={'n':n,'weighted_case_count':counts,'observations':len(qmass),'source_classes':54,'joint':{q+':'+str(s):str(p) for (q,s),p in sorted(cells.items())},'bayes':str(bayes),'normalization':'1'}
Path(sys.argv[3]).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
print('n',n,'total',counts,'Q',len(qmass),'exact normalization',sum(cells.values(),Q()),'bayes',float(bayes))

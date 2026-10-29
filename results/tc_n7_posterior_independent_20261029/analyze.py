#!/usr/bin/env python3
import argparse,collections,itertools,json
from fractions import Fraction as Q
from pathlib import Path
from source import likelihood
C=Q(15673386,10**9)
def weight(k,mask,cats):
 p=C**k*(1-C)**(3-k)/(144*[1,4,6,4][k]); v=[(1-C)/7,2*(1-C)/21,C/12]
 for i,cat in enumerate(cats):p*=v[cat]/((1-C/4) if mask>>i&1 else C/3)
 return p
def align(a,b):return min(sum(x!=p[int(y)] for x,y in zip(a,b)) for p in itertools.permutations('012'))
def execute(inp,keys,out):
 lines=Path(inp).read_text().splitlines(); ct=[list(map(int,x.split()))[1:] for x in lines[1:]]
 records=collections.Counter(); proofs={}; total=0
 for line in Path(keys).read_text().splitlines():
  parts=line.split(); k,mask,*cat=map(int,parts[:5]); text,read,shuffle,pairs=parts[5:]; total+=1
  assert len(text)==468 and len(read)==3 and len(shuffle)==7 and len(pairs)==6
  R=list(map(int,read)); S=list(map(int,shuffle)); swaps=[tuple(map(int,pairs[i:i+2])) for i in range(0,6,2)]
  decoded=[]; mapping={}; nextname=0
  for row in ct:
   deck=list(range(7))
   for x in row:
    a=next(a for a in range(3) if deck[R[a]]==x)
    if a not in mapping:mapping[a]=nextname;nextname+=1
    decoded.append(mapping[a]); T=list(range(7));i,j=swaps[a];T[i],T[j]=T[j],T[i];U=[S[T[v]] for v in range(7)]
    new=[None]*7
    for oldpos in range(7):new[U.index(oldpos)]=deck[oldpos]
    deck=new
  assert ''.join(map(str,decoded))==text
  inv={v:k for k,v in mapping.items()}; pos=0
  for row in ct:
   deck=list(range(7))
   for x in row:
    a=inv[int(text[pos])];pos+=1;assert deck[R[a]]==x
    T=list(range(7));i,j=swaps[a];T[i],T[j]=T[j],T[i];U=[S[T[v]] for v in range(7)]
    new=[None]*7
    for oldpos in range(7):new[U.index(oldpos)]=deck[oldpos]
    deck=new
  records[(text,k,mask,tuple(cat))]+=1;proofs[text]=(read,shuffle,pairs)
 masses=collections.defaultdict(Q); source={}
 for text,k,mask,cat in records:
  if text not in source:
   rows=[[int(c) for c in text[i:i+52]] for i in range(0,468,52)];source[text]=likelihood(rows)
  p,_=source[text];masses[text]+=records[(text,k,mask,cat)]*weight(k,mask,cat)*p
 Z=sum(masses.values(),Q());assert Z>0
 post={s:v/Z for s,v in masses.items() if v};assert sum(post.values(),Q())==1
 radius=9
 lower=max((sum((v for t,v in post.items() if align(s,t)<=radius),Q()),s) for s in post)
 upper=max(sum((v for t,v in post.items() if align(s,t)<=2*radius),Q()) for s in post)
 verdict='attainable' if lower[0]>=Q(98,100) else ('unattainable' if upper<Q(98,100) else 'UNKNOWN')
 data={'records':total,'type_cells':len(records),'all_classes':len(masses),'zero_source_classes':sum(not p for p,_ in source.values()),'classes':{s:str(p) for s,p in sorted(post.items())},'unnormalized':{s:str(p) for s,p in sorted(masses.items())},'coefficients':{'|'.join([s,str(k),str(mask),''.join(map(str,cat))]):v for (s,k,mask,cat),v in sorted(records.items())},'likelihood_sum':str(Z),'bayes':str(max(post.values())),'radius':radius,'lower':str(lower[0]),'upper':str(upper),'verdict':verdict,'center':lower[1],'proofs':proofs}
 Path(out).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
 print('records',total,'classes',len(masses),'zero',data['zero_source_classes'],'verdict',verdict)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('keys');p.add_argument('output');a=p.parse_args(); execute(a.input,a.keys,a.output)

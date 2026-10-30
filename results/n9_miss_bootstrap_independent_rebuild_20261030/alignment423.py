#!/usr/bin/env python3
import pathlib,json,itertools
from rebuild423 import load,masks,dist,dump
R=pathlib.Path(__file__).parent; out=[]
for tag in (289100001,289100003,289100005):
 p=load(R/'generated'/('pool001.json' if tag==289100001 else f'pool{tag}.json')); ts=p['tokens']; mm=list(map(masks,ts)); mismatches=0; naive=0
 for i in range(len(ts)):
  for j in range(i,len(ts)):
   m0=sum((mm[i][a]&mm[j][a]).bit_count() for a in range(3)); m1=(mm[i][0]&mm[j][0]).bit_count()+(mm[i][1]&mm[j][2]).bit_count()+(mm[i][2]&mm[j][1]).bit_count(); near=476-max(m0,m1)<=9
   if near!=(j in p['balls'][i]):mismatches+=1
   if i<8 and j<8:
    a=bytes.fromhex(ts[i]);b=bytes.fromhex(ts[j]);d=min(sum(x!=perm[y] for x,y in zip(a,b)) for perm in itertools.permutations(range(3)));assert d==dist(ts[i],ts[j]);naive+=1
 out.append({'tag':tag,'pairs':len(ts)*(len(ts)+1)//2,'six_vs_two_neighborhood_differences':mismatches,'independent_naive_pairs':naive})
 dump(R/'generated/alignment.json',out)
print(json.dumps(out))

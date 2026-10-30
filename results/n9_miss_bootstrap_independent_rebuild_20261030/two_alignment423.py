#!/usr/bin/env python3
import pathlib,json
from fractions import Fraction as F
from rebuild423 import load,masks,dump
R=pathlib.Path(__file__).parent;out=[]
for tag in (289100001,289100003,289100005):
 p=load(R/'generated'/('pool001.json' if tag==289100001 else f'pool{tag}.json'));ts=p['tokens'];mm=list(map(masks,ts));ball=[]
 for i in range(len(ts)):
  row=[]
  for j in range(len(ts)):
   m0=sum((mm[i][a]&mm[j][a]).bit_count() for a in range(3));m1=(mm[i][0]&mm[j][0]).bit_count()+(mm[i][1]&mm[j][2]).bit_count()+(mm[i][2]&mm[j][1]).bit_count()
   if 476-max(m0,m1)<=9:row.append(j)
  ball.append(row)
 w=list(map(F,p['weights'])); eligible=[i for i in range(len(ts)) if w[i]>0];pick=min(eligible,key=lambda i:(-sum((w[j] for j in ball[i]),F(0)),ts[i]));
 out.append({'tag':tag,'different_neighborhoods':sum(x!=y for x,y in zip(ball,p['balls'])),'selected_hash_two':p['hashes'][pick],'selected_hash_six':p['hashes'][p['selected']],'selected_same':pick==p['selected']})
dump(R/'generated/two_alignment.json',out);print(json.dumps(out))

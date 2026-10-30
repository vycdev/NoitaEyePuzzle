#!/usr/bin/env python3
import json
from diagnostic596 import triangles,fixed_segments
# 1027 characters in nine streams, with three non-identical mapped bodies.
base=list(range(26))+[0,1,2,3,4,5]
S=[[((base[t%32]+shift)%83) for t in range(1027)] for shift in [0,30,55,0,0,0,0,0,0]]
H=[]
for a,b in [(0,1),(1,2),(0,2)]:
    H.append(dict(i=a,j=b,start=0,end=32,offset=0,arrows=sorted({(x,y) for x,y in zip(S[a][:32],S[b][:32])})))
assert triangles(S,H)['support']==26
F={0:{0,1}};G={0:{31}};both={0:{0,1,31}}
expected={'baseline':26,'F_only':26,'G_only':26,'both':26}
out={}
for name,mask in [('baseline',{}),('F_only',F),('G_only',G),('both',both)]:
    t,p=fixed_segments(S,H,mask);out[name]={'support':t['support'],'lengths':[h['end']-h['start'] for h in p]};assert t['support']==expected[name]
# Two separated short fragments cannot be rejoined to pass length 24.
t,p=fixed_segments(S,H,{0:{16}});assert t['support']==0 and len(p)==2
print(json.dumps({'arithmetic_full_length_fixture':out,'gap_not_joined':True,'qualification':'injected masks, not a physical F-only/G-only plant'},sort_keys=True))

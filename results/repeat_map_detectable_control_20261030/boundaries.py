import json
from study import *
clock('before_boundaries',1200)
def seq(n, repeats):return list(range(n-repeats))+list(range(repeats))
def packet(s,m):return [s,[m[x] for x in s]]
perm=list(range(83));perm=perm[1:]+perm[:1]
a=seq(24,3); b=seq(24,2)
cases=[packet(a,perm),packet(a[:23],perm),packet(b,perm)]
# Six equality positions, exactly one quarter: fix symbols 3..8, permute the rest.
m=list(range(83));other=[i for i in range(83) if i not in range(3,9)];rot=other[1:]+other[:1]
for x,y in zip(other,rot):m[x]=y
cases.append(packet(a,m));cases.append(packet(a,list(range(83))))
h=fast(cases)
assert [len(x) for x in h]==[1,0,0,1,0], [len(x) for x in h]
assert h[3][0]['literal_equalities']==6
# Both offset signs, independent detector agrees.
base=seq(28,5);S=[[80,81,82]+base, [perm[x] for x in base]+[80,81,82]]
T=[S[1],S[0]]
for P in (S,T):
 H=fast([P])[0]; assert any(abs(x['offset'])==3 for x in H);assert sorted(H,key=lambda x:(x['i'],x['j'],x['offset'],x['start']))==sorted(direct(P),key=lambda x:(x['i'],x['j'],x['offset'],x['start']))
e=[((0,0),(1,0)),((0,0),(1,0)),((1,0),(2,0)),((2,0),(0,0))];g=graph(e);assert (g['R'],g['J'],g['M'],g['edges'],g['edge_origins'])==(3,1,2,3,4)
(O/'BOUNDARIES.json').write_text(json.dumps({'length_23_24':True,'strength_2_3':True,'equality_tie_and_identity':True,'both_offsets':True,'duplicate_and_cycle':True},indent=2)+'\n');clock('after_boundaries')

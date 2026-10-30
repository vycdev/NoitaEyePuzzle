"""Hand-enumerated partition, opportunity, detector and ratio boundary carriers."""
from fractions import Fraction as F
from random import Random
from partial import extract_pts,extract_card
from detector import windows,detect
L=(98,102,117,101,136,123,118,119,113)
S=[[0]*n for n in L]
S[2][1]=1
for t,xyz in enumerate(((0,1,2),(0,0,1),(0,1,0),(1,0,0),(0,0,0)),2):
 for i,x in enumerate(xyz):S[i][t]=x
v,z=extract_pts(S);n=L[0]-2
assert [v[f'T.triple0_cat{i}'] for i in range(5)]==[F(1,n)]*4+[F(n-4,n)]
assert all(v[f'T.triple1_cat{i}']==0 for i in range(5))
assert z['T']['transitions'][0][1]==z['T']['transitions'][1][2]==z['T']['transitions'][2][3]==z['T']['transitions'][3][4]==1
assert z['T']['transitions'][4][4]==n-5
for drop in (0,1,2):
 a,z=extract_pts(S,drop);assert z['T']['triples'][0]==[] and all(a[f'T.triple0_cat{i}']==0 for i in range(5))
# Exactly one 24-long maximal bijective window with 1/4 literal matches.
a=[i%4 for i in range(24)];b=[[0,4,5,6][i%4] for i in range(24)]
assert (0,24,0,24) in windows(a,b)
assert not windows(a[:23],b[:23])
assert (0,24,0,24) not in windows(a,[0 if i%4<2 else [5,6][i%4-2] for i in range(24)])
# Every context within each message is unique, so opportunity defaults are zero.
r=Random(325000001);S=[[r.randrange(83) for _ in range(n)] for n in L]
a,z=extract_pts(S)
assert a['S.context3_opportunities']==a['S.context3_consistent_pairs']==a['S.context3_consistency']==a['S.context3_has_opportunity']==0
# One pair with d=24 and deliberately placed hits; all other pairs d=0.
def carrier(late):
 s=[[((j*13+i*7)%83) for j in range(n)] for i,n in enumerate(L)]
 for i in range(2,9):s[i][0]=i+20
 s[0][0]=0;s[1][0]=0;s[1][:24]=s[0][:24]
 for t in range(24,min(L[0],L[1])):s[1][t]=(s[0][t]+1)%83
 for lag in ([1,5,17] if late else [1,5]):s[1][24+lag]=s[0][24+lag]
 return s
for late in (True,False):
 s=carrier(late);a,z=extract_card(s,detected=detect(s));assert a['C.S2']==(3 if late else 2)
 assert a['C.R_ratio_defined']==int(late)
 if not late:assert a['C.R_early_over_R_flat']==0
print('triple partition/row, context absence, cutoff/maximality and finite/infinite ratio fixtures pass')

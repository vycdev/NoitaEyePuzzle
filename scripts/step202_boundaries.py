import json,pathlib,step202_counter as d
P=pathlib.Path('results/self_window_complete_screen_20261029')
a=list(range(21))+[18,19,20];b=[x if x<6 else x+30 for x in a]
assert d.fast_windows(a,b)==[(0,0,24,3,6)]
b7=[x if x<7 else x+30 for x in a];assert d.fast_windows(a,b7)==[]
a2=list(range(22))+[20,21];assert d.fast_windows(a2,[x+30 for x in a2])==[]
p=list(range(23))+[0,1,2];q=[x+30 for x in p]
r=d.fast_windows(p+[80],q+[30]);assert (0,0,26,3,0) in r
assert d.windows(p+[80],q+[30])==r
left=d.fast_windows([80]+p,[30]+q);assert (1,1,26,3,0) in left
# At cut 1 the retained suffix has strength 2, hence is rejected.
assert d.fast_windows(p,q,1,1)==[] and d.windows(p,q,1,1)==[]
body=p+[70,71]+q; assert (0,28,26,3,0) in d.fast_windows(body,body,0,0,28)
# Literal copy fails; self windows with overlapping spans retained and match direct.
assert d.fast_windows(p,p)==[]
over=[(i*11+3)%83 for i in range(72)];over[10:22]=[0,1,2,3,4,5,6,7,8,0,1,2]
for i in range(12,38):over[10+i]=(over[10+i-12]+30)%83
assert d.fast_windows(over,over,0,0,12)==sorted(d.windows(over,over,0,0,12));assert any(i<j<i+n for i,j,n,_,_ in d.fast_windows(over,over,0,0,12))
(P/'BOUNDARIES.json').write_text(json.dumps({'pass':True,'strength3_span24_literal6':d.fast_windows(a,b),'literal7_rejected':True,'strength2_rejected':True,'inverse_only_right_conflict':[80,30],'inverse_only_left_conflict':[80,30],'span26_lag28':True,'cut_equal':True,'overlap':True},indent=2)+'\n')
print('boundary checks pass')

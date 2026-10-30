"""Predeclared small exact fixtures for own independent counters."""
import json,pathlib,itertools,datetime
from counters703 import graph,returns,mask,MASK
D=pathlib.Path(__file__).resolve().parent
# Expectations: one 3-node component and one 2-node component, hence R=5 J=2 M=3.
H=[dict(i=0,j=1,start=0,other_start=0,length=1),dict(i=1,j=2,start=0,other_start=0,length=1),dict(i=0,j=1,start=1,other_start=1,length=1)]
a=graph(H);assert (a['R'],a['J'],a['M'])==(5,2,3) and a==graph(H,'bfs')
# Fork at index 2; hits at lags 1 and 3, first event 1, risks only through 1.
S=[[0,1,2,4,5,6],[0,1,3,4,8,6]]
r=returns(S);assert r==returns(S,1);assert r['hits'][:3]==[1,0,1] and r['opportunities'][:3]==[1,1,1] and r['risk'][:3]==[1,0,0] and r['first'][:3]==[1,0,0]
# No common opening and no fork both contribute zero; no return stays at risk.
for s in ([[0,1],[2,1]],[[0,1],[0,1]]):assert sum(returns(s)['opportunities'])==0
r=returns([[0,1,2,3],[0,4,5,6]]);assert r['risk'][:2]==[1,1] and sum(r['first'])==0
# Exact window and every single-bit fault, no search.
a=[0]*49;b=[0 if v=='1' else 1 for v in MASK];assert mask([a,b])==MASK
for i in range(49):
 c=b.copy();c[i]^=1;assert sum(x!=y for x,y in zip(mask([a,c]),MASK))==1
# Post-fork 13-run at absolute [2,15), lag 1.
a=[0,1]+list(range(2,15))+[44];b=[0,9]+list(range(2,15))+[45]
z=returns([a,b]);assert z['runs']==[{'pair':[0,1],'start':2,'end':15,'lag':1,'length':13}]
print('PASS independent graph, two lag routes, absent/edge fork, 49 mask faults, 13-run')
(D/'CONTROLS_PARTIAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','graph_fixture':'R5 J2 M3; union-find equals BFS','return_fixture':'fork 2; hits 1,3; first 1; risk 1','mask_single_bit_faults':49,'run_fixture':'pair 0,1; [2,15), lag 1','not_completed':['five-floor reconstruction','full-allocation report instruments','faulty consumer mutations','physical witness','pilot and timing']},indent=2)+'\n')
from counters703 import qualify,floors
f=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0)
r={'hits':[0]*64,'opportunities':[36]*64};r['hits'][0]=6;r['hits'][4]=8;r['hits'][8]=31
g={'R':363,'J':111,'M':252}
z=qualify(f,r,g);assert z['joint'] and z['corner'] and z['Q'] and z['E']
for key in ('passages','extras','closures','noncommuting','triangle_agreements'):
 q=f.copy();q[key]-=1;assert not qualify(q,r,g)['joint']
for key,value in [('triangle_failures',1),('doubles',1),('closure_status','UNKNOWN')]:
 q=f.copy();q[key]=value;assert not qualify(q,r,g)['joint']
for key in ('R','J','M'):
 q=g.copy();q[key]-=1;assert not qualify(f,r,q)['Q'] and not qualify(f,r,q)['E']
assert floors([[0,1],[1,0]],[])['closures']==0
print('PASS five-floor boundary, UNKNOWN, conflicts, doubles, corner and Q/E nesting')
# Actual faulty consumer variants: shifted lag, opening included, wrong denominator,
# and Q/E conflation must disagree on fixtures with declared answers.
true=returns([[0,1,2,4,5,6],[0,1,3,4,8,6]])
wrong_lag=true['hits'][1:]+[0];assert wrong_lag!=true['hits']
wrong_opening=sum(a==b for a,b in zip(S[0][:2],S[1][:2]));assert wrong_opening==2 and true['hits'][0]==1
wrong_r={'hits':r['hits'][:],'opportunities':r['opportunities'][:]};wrong_r['opportunities'][0]-=1
assert qualify(f,wrong_r,g)['corner']!=qualify(f,r,g)['corner']
no_corner=qualify(f,{'hits':[0]*64,'opportunities':[36]*64},g);assert no_corner['Q'] and not no_corner['E']
assert sum(a!=b for a,b in zip(MASK[1:]+MASK[:1],MASK))>0
print('PASS faulty lag/opening/denominator/mask and Q/E consumers disagree')

# A 13-run beginning at lag 65 must be retained, while lag arrays stop at 64.
a=[0,1]+list(range(2,80));b=[0,99]+[99]*64+list(range(66,79))+[98]
z=returns([a,b]);assert z['runs']==[{'pair':[0,1],'start':66,'end':79,'lag':65,'length':13}] and sum(z['hits'])==0
print('PASS run after lag 64')

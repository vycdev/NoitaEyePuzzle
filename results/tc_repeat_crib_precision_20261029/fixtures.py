from spec_detector import graph, detect
# Overlap and reverse-duplicate edge deduplication, singleton, and false bridge.
w=[(0,1,0,0,3,()),(0,1,1,1,2,()),(1,0,0,0,3,()),(1,2,0,0,1,())]
g=graph([4,3,1],w)
assert len(g['direct'])==4 and len(g['closure'])==5 and g['rank']==4
assert ((0,3),) in g['components']
assert any(len(c)==3 for c in g['components'])
truth=['AAAQ','AAB','B']; pure=[len({truth[i][j] for i,j in c})==1 for c in g['components'] if len(c)>1]
assert pure.count(False)==2
# A bijective relabelled sequence has one maximal passage, with overlap excluded.
a=[0,1,2]*10;b=[3,4,5]*10
hits=detect([a,b]); assert any(x[2:5]==(0,0,30) for x in hits)
print('fixtures PASS')
# Five disjoint assertions: exactly four true and one false; all-true twin.
w=[(0,1,0,0,5,())]; g=graph([5,5],w)
def score(a,b): return sum(a[x[1]]==b[y[1]] for x,y in g['direct'])
assert score('AAAAA','AAAAA')==5 and score('AAAAA','AAAAB')==4
# False bridge joins two pure two-node components into one impure component.
g=graph([2,2],[(0,1,0,0,1,()),(0,1,1,1,1,()),(0,1,0,1,1,())])
assert len([c for c in g['components'] if len(c)>1])==1
assert len({['AA','AB'][i][j] for i,j in g['components'][0]})==2
print('capability controls PASS: 5/5, 4/5, false bridge')

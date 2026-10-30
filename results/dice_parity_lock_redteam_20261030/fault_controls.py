"""Exercise intentionally faulty implementations against concrete fixtures."""
import json
from pathlib import Path
from redteam import graph, check, expect_fail

out=Path(__file__).resolve().parent
def seam(bodies):
    v,e,u=graph(bodies)
    for a,b in zip(bodies,bodies[1:]):
        if a and b:e.add(tuple(sorted((a[-1],b[0]))))
    return v,e,u
def continued(bodies):
    return graph([sum(bodies,[])])
bodies=[[0,1,2],[0,3]]
assert graph(bodies)[2]==0 and continued(bodies)[2]==1
assert seam(bodies)[1]-graph(bodies)[1]=={(0,2)}
assert graph([[0,1,0,2],[1,2,3],[0]])[2]==1
assert graph([[4],[4,4]])[2]==1

v={0,1,2,3,4,5}; e={(0,1),(1,2),(0,2),(3,4),(4,5),(3,5)}
d=[2,5]; c={0:0,1:1,3:0,4:1}
def faulty_checker(cycles):
    # Deliberately ignores oddness, repetition, disjointness and edge membership.
    return all(set(cycle)<=v for cycle in cycles)
faults={'even':[[0,1]],'repeated':[[0,1,0]],'overlap':[[0,1,2],[0,1,2]],'absent_edge':[[0,1,3]]}
for name,cycles in faults.items():
    assert faulty_checker(cycles)
    expect_fail(lambda:check(v,e,d,c,cycles))
def bad_colouring_checker(colors):
    return set(colors)==v-set(d)
bad={0:0,1:0,3:0,4:1};assert bad_colouring_checker(bad)
expect_fail(lambda:check(v,e,d,bad,[[0,1,2]]))
result={'reset_fixture':bodies,'reset_U':0,'continued_U':1,'extra_seam':[0,2], 'other_unequal_body_fixture_U':[1,1], 'faulty_implementations_caught':['seam','continued','even','repeated','overlap','absent_edge','invalid_colouring'],'result':'PASS'}
(out/'FAULT_CONTROLS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))

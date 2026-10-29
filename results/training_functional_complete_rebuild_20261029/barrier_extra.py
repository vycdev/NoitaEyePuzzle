import itertools as it, json, tempfile, pathlib
from primitives import *
from validators import *
from barrier import enc

def main():
    # Noncommuting factors/shuffle and different traversal constructions.
    s=(1,2,3,0); f=((0,1),(1,2)); g=((1,2),(0,1))
    assert action(s,f)!=action(s,g)
    readers=(0,2); acts=[action(s,f),action(s,g)]
    words=[w for k in range(4) for w in it.product(range(2),repeat=k)]
    for w in words: assert reverse_dependencies([w],readers,acts)==prefix_dependencies([w],readers,acts)
    assert len(reverse_dependencies([()],readers,acts)[0])==0
    assert len(reverse_dependencies([(0,)],readers,acts)[0])==1
    # Certificates: valid edges forming a cycle must still fail.
    u=(1,2,0); a=[u]; c=[[u]]
    assert verify_rooted(3,(0,),a,c,{0:None,1:(0,0),2:(1,0)})
    assert not verify_rooted(3,(0,),a,c,{0:(2,0),1:(0,0),2:(1,0)})
    assert not verify_rooted(3,(0,),a,c,{0:None,1:(2,0),2:(1,0)})
    assert not verify_rooted(3,(0,),a,c,{0:None,1:(0,0)})
    assert count_check(3,{0},[[(0,1,2),(1,0,2)]],4)
    assert not count_check(3,{0},[[(0,1,2),(1,0,2)]],6)
    assert not count_check(3,{0},[[(0,1,2),(0,1,2)]],4)
    assert classify(True,True,True,True)=='PASS'
    assert classify(True,True,True,False)=='UNKNOWN'
    assert classify(True,False,True,True)=='DISCREPANCY'
    assert classify(False,True,True,True)=='BLOCKED_INPUT'
    identity=(0,1,2); assert equivalent(identity,[u],identity,[u],(0,))
    assert not equivalent(identity,[u],(1,0,2),[u],(0,))
    # Paired-state all-word closure compared to an independent bounded BFS: at
    # most (3!)^2 states, so 36 steps explores every reachable pair.
    tests=0
    ps=list(it.permutations(range(3)))
    for x,y in it.product(ps,repeat=2):
      for a,b in it.product(ps,repeat=2):
       seen={(x,y)}; frontier={(x,y)}; ok=True
       for depth in range(37):
        if any(z[0][0]!=z[1][0] for z in frontier): ok=False; break
        nxt={(tuple(p[a[i]] for i in range(3)),tuple(q[b[i]] for i in range(3))) for p,q in frontier}-seen
        if not nxt: break
        seen |= nxt; frontier=nxt
       assert equivalent(x,[a],y,[b],(0,))==ok; tests+=1
    print(json.dumps({'paired_state_cases':tests,'targeted_N4':'PASS','root_and_product_mutations':'PASS','classification':'PASS','status':'PARTIAL','remaining':'real missing/truncated/corrupt file finalizer and multi-letter exhaustive all-word, menu and late distinction fixtures'},indent=2))
if __name__=='__main__': main()

import itertools, math, random, json
import numpy as np
from audit import train,score,anonymous,checks

def reference(bodies,A,order):
    b2={};b3={}
    for b in bodies:
        for x,y in zip(b,b[1:]): b2[x,y]=b2.get((x,y),0)+1
        for x,y,z in zip(b,b[1:],b[2:]): b3[x,y,z]=b3.get((x,y,z),0)+1
    uni=[sum((x,y) in b2 for x in range(A)) for y in range(A)]; uni=[x/sum(uni) for x in uni]
    def kn(counts,h,x,lower):
        vals=[counts.get(h+(z,),0) for z in range(A)]; n=sum(vals)
        return (max(vals[x]-.75,0)+.75*sum(v>0 for v in vals)*lower)/n if n else lower
    q=[[kn(b2,(h,),x,uni[x]) for x in range(A)] for h in range(A)]
    cont={(h,x):sum((z,h,x) in b3 for z in range(A)) for h in range(A) for x in range(A)}
    r=[[[kn(b3,(a,b),x,kn(cont,(b,),x,uni[x])) for x in range(A)] for b in range(A)] for a in range(A)]
    return uni,q,r

def finalizer(state):
    if state.get('corrupt') or state.get('missing') or not state.get('barrier'):return 'STOP'
    return 'PASS' if state.get('same') else 'DISCREPANCY'

def main():
    for A in range(2,5):
        rng=random.Random(200+A); bodies=[[rng.randrange(A) for _ in range(n)] for n in (23,19,7)]
        m=train(bodies,A,3); ref=reference(bodies,A,3)
        for i in range(3): assert np.allclose(m[i],ref[i],rtol=0,atol=1e-15)
        for order in (2,3):
            vals=[score(m,[[p[x] for x in b] for b in bodies],order) for p in itertools.permutations(range(A))]
            mx=max(vals); assert abs(anonymous(m,bodies,order)-(mx+math.log(sum(math.exp(x-mx) for x in vals)/len(vals))))<1e-9
    m=train([[0,1,2,0,1,1,2]*20],3,3)
    assert score(m,[[0,1],[1,2]],3)!=score(m,[[0,1,1,2]],3)
    assert score(m,[[0,1,1,2]],3)!=score(m,[[2,1,1,0]],3)
    assert score(m,[[]],3)==0 and anonymous(m,[[]],3)==0
    for bad in ([],[[]],[[0,4]],[[0]]):
        try: train(bad,3,3)
        except ValueError: pass
        else: raise AssertionError(bad)
    assert [finalizer(x) for x in ({'barrier':True,'same':True},{'barrier':True,'same':False},{'barrier':False},{'barrier':True,'corrupt':True},{'barrier':True,'missing':True})]==['PASS','DISCREPANCY','STOP','STOP','STOP']
    print(json.dumps({'result':'PASS','cyclic_control':checks(),'reference_A2_to_A4':'PASS','reset_map_mutations':'PASS','invalid_empty_zero_support':'PASS','finalizer_paths':'PASS'}))
if __name__=='__main__':main()

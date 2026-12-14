"""Inject known words, including multiset ties and end-of-cycle starts."""
from main import S,A,P,save,ordered,build,execute,state
from phases import preamble

def emit(seed,law):
    result=[]
    for i in range(9):
        seed=seed*A%P
        result.append([int(seed/P*83),round(seed/P*82),int(83*(seed*4.656612875e-10))][law])
    return result

def run():
    data={}
    truth=set()
    ties=0
    for law in range(3):
        states=[1,P-1,S]+[state(-i,1) for i in range(1,9)]
        z=2
        while len(states)<19:
            if len(set(emit(z,law)))<9 and z not in states:states.append(z)
            z+=1
        for s in states:
            key=len(data)
            v=emit(s,law)
            ties+=len(set(v))<9
            index=1+key%8
            data[key]=v[index:]+v[:index]
            truth.add((key,law,s))
    times={}
    hits=[]
    for name in ['orders','orbit']:
        build(name)
        prefix='\n'.join(preamble())+'\n' if name=='orders' else ''
        logs,times[name]=execute(name,prefix+ordered(data))
        got={tuple(map(int,line.split()[1:])) for line in logs[:-1]}
        assert truth<=got
        for k,law,s in got:
            assert sorted(data[k])==sorted(emit(s,law))
        hits.append(got)
    assert hits[0]==hits[1]
    result=dict(plants=len(truth),repeats=ties,found=len(truth & hits[0]),verified_matches=len(hits[0]),seconds=times)
    save('test_orders.json',result)
    print(result)
if __name__=='__main__':run()

"""Clean recovery and complete reduced-prime optimum-set checks."""
from sy1273_consensus import *

def brute(p):
    n=p['n'];a=p['a'];assert a==2;obs=observations(p);best=-1;found=set()
    # Eliminate both offsets exactly for each gauge-fixed permutation. Their
    # best distinct pair is sufficient, avoiding an n^2 loop per permutation.
    for tail in itertools.permutations(range(1,n)):
        pi=(0,)+tail;votes=[[0]*n for _ in range(a)]
        for x,y,t,d in obs:votes[x][(pi[y]-t)%n]+=1
        maxes=[max(v) for v in votes];opts=[[u for u in range(n) if v[u]==z] for v,z in zip(votes,maxes)]
        pairs=[(u,v) for u in opts[0] for v in opts[1] if u!=v]
        value=sum(maxes)
        if not pairs:
            value=max(votes[0][u]+votes[1][v] for u in range(n) for v in range(n) if u!=v)
            pairs=[(u,v) for u in range(n) for v in range(n) if u!=v and votes[0][u]+votes[1][v]==value]
        if value>best:best=value;found=set()
        if value==best:
            found.update((pi,oo) for oo in pairs)
    return best,found

def main():
    clock('stage1_correctness_start',True);rows=[]
    for seed in (1273001,1273002):
        rng=random.Random(seed);q=list(range(83));rng.shuffle(q);inv=[q.index(i) for i in range(83)];rs=rules().banks(83,27)
        # Each letter is observed at each coordinate: clean equations identify
        # the entire cycle, independently of the initialization.
        text=[[a]*83 for a in range(27)]
        p=dict(n=83,a=27,crib=text,ciphertext=[[inv[(rs[a]+t)%83] for t in range(83)] for a in range(27)])
        out=solve(p,30,.3);true=[(v-q[0])%83 for v in q]
        assert out['pi']==true and out['score']==2241 and out['optimum_proved']
        rows.append(dict(seed=seed,score=out['score'],names_correct=83,status=out['status'],seconds=out['seconds']))
    dump('CLEAN1273',dict(status='PASS',rows=rows))
    # Prime11 exhaustive gauge-fixed names:10!=3,628,800. Two corrupted
    # equations distinguish a robust optimum check from a clean roundtrip.
    n=11;rng=random.Random(1273011);q=list(range(n));rng.shuffle(q);inv=[q.index(i) for i in range(n)]
    text=[[0]*11,[1]*11];ct=[[inv[(3*a+t)%n] for t in range(n)] for a in range(2)]
    ct[0][8]=ct[0][9];ct[1][7]=ct[1][6]
    p=dict(n=n,a=2,crib=text,ciphertext=ct);write(G/'inputs/tiny11.json',p)
    out=solve(p,50,.1,True);write(G/'outputs/tiny11.json',out)
    start=time.monotonic();value,found=brute(p)
    actual={(tuple(pp),tuple(oo)) for pp,oo in out['optimal_set']}
    assert value==out['score'] and actual==found
    dump('TINY1273',dict(status='PASS',n=n,gauge_fixed_permutations=math.factorial(n-1),
        optimum=value,optimal_assignments=len(found),sets_equal=True,brute_seconds=time.monotonic()-start,
        input=pin(G/'inputs/tiny11.json'),output=pin(G/'outputs/tiny11.json')))
    clock('stage1_correctness_complete');print('CLEAN and prime11 exhaustive sets PASS',flush=True)
if __name__=='__main__':main()

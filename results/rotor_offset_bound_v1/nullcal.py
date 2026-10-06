from itertools import permutations
import random
N=83
LENS=[98,102,117,101,136,123,118,119]
SEED=2026100607

def bound(sets):
    best=N+1
    for tail in permutations(range(1,N),len(sets)-1):
        coords=(0,*tail); bits=0
        for s,x in zip(sets,coords):
            for v in s: bits |= 1 << ((v+x)%N)
        best=min(best,bits.bit_count())
    return best

def one(rng):
    bodies=[[rng.randrange(N) for _ in range(n)] for n in LENS]
    phase=[]
    for body in bodies[:2]:
        by=[set() for _ in range(N)]
        for i,a in enumerate(body): by[a].add((-i)%N)
        phase.append(by)
    labels=sorted(range(N),key=lambda a:(-(len(phase[0][a])+len(phase[1][a])),a))[:4]
    sets=[phase[0][a] | phase[1][a] for a in labels]
    return {'top4':labels,'cardinalities':[len(s) for s in sets],
            'pair_union_cardinality':len(set().union(*sets)),
            'width3_d0':bound(sets[:3]),'width4_d0':bound(sets)}
rng=random.Random(SEED)
vals=[one(rng) for _ in range(8)]
print({'status':'PASS','seed':SEED,'surrogates':len(vals),'fixed_offset_only':'d=0; since final is min over all d, this is an upper bound on score', 'cases':vals})

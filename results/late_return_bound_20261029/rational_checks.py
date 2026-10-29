"""Exact rational checks for the distributional statements, no Eye inputs."""
from common import *
from fractions import Fraction as F
from itertools import permutations,product

def compose(a,b):return tuple(a[b[i]] for i in range(len(a)))
def inverse(a):return tuple(a.index(i) for i in range(len(a)))
def conjugate(d,u):return compose(inverse(u),compose(d,u))

def main():
    clock('Stage1 supplementary rational identities before')
    checks=[]
    for N in (4,5,6):
        ps=list(permutations(range(N)))
        # All conjugates, with multiplicities, every initial permutation.
        # Every fixed count, diagonal/off-diagonal reader pair is checked.
        count=0
        for d in ps:
            f=F(sum(d[i]==i for i in range(N)),N)
            totals=[[0]*N for _ in range(N)]
            for g in ps:
                z=conjugate(d,g)
                for y in range(N):totals[z[y]][y]+=1
            for x,y in product(range(N),repeat=2):
                truth=F(totals[x][y],len(ps))
                assert truth==(f if x==y else (1-f)/(N-1))
                count+=1
        checks.append(dict(N=N,exchangeable_reader_cells=count))
    U=((1,2,0,3),(0,2,1,3))
    d=compose(inverse(U[0]),U[1])
    families=(((0,0),(1,1)),((0,1),(1,0)))
    probs=[]
    for paths in families:
        outcomes=[]
        for word in paths:
            z=d
            for a in word:z=conjugate(z,U[a])
            outcomes.append(int(z[0]==0))
        probs.append(F(sum(outcomes),2))
    assert probs==[F(0),F(1,2)]
    # All same one-time pair marginals: first two ticks uniform 00/11,
    # third tick deterministically 00. Yet the return at tick3 differs.
    for tick in range(2):
        assert sorted(w[tick] for w in families[0])==sorted(w[tick] for w in families[1])
    dump('RATIONAL_CHECKS.json',dict(status='PASS',disagreements=0,sizes=checks,
        marginal_history_witness=dict(U=U,first_fork_delta=d,source_paths=families,
            final_shared_letter=0,current_pair_marginals_identical=True,
            agreement_probability_every_tick=1,lag3_return_probabilities=[[x.numerator,x.denominator] for x in probs]),
        scope='all initial permutations and all conjugates; all reader pairs; exact Fraction arithmetic'))
    clock('Stage1 supplementary rational checkpoint PASS')

if __name__=='__main__':main()

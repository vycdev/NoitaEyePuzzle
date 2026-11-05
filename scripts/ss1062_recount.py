"""Independent exact probability DP and task-local puzzle witness/account recount."""
from ss1062_common import *
from fractions import Fraction

def chance_dp(counts,M):
    # Choose the covered sites directly. A qualifying label is absent iff its
    # selected occupancy is0. Collapse absence counts>=2into state2.
    dp=[[0]*(M+1) for _ in range(3)];dp[0][0]=1
    for c in counts:
        nxt=[[0]*(M+1) for _ in range(3)]
        for missed in range(3):
            for used,v in enumerate(dp[missed]):
                if not v:continue
                for take in range(min(c,M-used)+1):
                    m=min(2,missed+int(c>=7 and take==0));nxt[m][used+take]+=v*math.comb(c,take)
        dp=nxt
    total=math.comb(sum(counts),M);assert sum(row[M] for row in dp)==total
    return Fraction(dp[2][M],total)

def probability():
    facts=read(R/'FACTS1062.json');counts=list(facts['counts'].values());M=facts['chance']['covered_positions'];p=chance_dp(counts,M)
    old=Fraction(int(facts['chance']['exact_numerator']),int(facts['chance']['exact_denominator']));assert p==old
    from ss1062_facts import chance
    toys=[]
    for cs,m in [([7,7,6],4),([7,7,7,1],3),([7,7,1],1)]:
        labels=sum(([i]*c for i,c in enumerate(cs)),[]);good=0;total=0
        for covered in itertools.combinations(range(len(labels)),m):
            seen={labels[i] for i in covered};good+=sum(c>=7 and i not in seen for i,c in enumerate(cs))>=2;total+=1
        exact=Fraction(good,total);a=chance(dict(enumerate(cs)),m,sum(cs));assert exact==chance_dp(cs,m)==Fraction(int(a['exact_numerator']),int(a['exact_denominator']))
        toys.append(dict(counts=cs,covered=m,exhaustive_subsets=total,favorable=good))
    write(R/'PROBABILITY_RECOUNT1062.json',dict(status='PASS',independent_dp_probability=float(p),exact_numerator=str(p.numerator),exact_denominator=str(p.denominator),toys=toys,method='Direct covered-occupancy binomial DP,three absence states;independent of frozen inclusion-exclusion polynomial. Tiny site-subset exhaustive enumeration agrees.'))

if __name__=='__main__':
    clock('stage6_recount_before');probability();clock('stage6_probability_recount_complete')

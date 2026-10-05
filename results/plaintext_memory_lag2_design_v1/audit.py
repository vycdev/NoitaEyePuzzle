"""Exact d=2 plaintext-memory support feasibility, synthetic only."""
import itertools, random, sys


def explicit(ok,msg):
    if not ok: raise RuntimeError(msg)


def decode(c,beta,delta,q0,q1,modulus):
    q=[q0%modulus,q1%modulus]
    for i in range(2,len(c)):
        q.append((c[i]+beta*q[i-2]+delta)%modulus)
    return q


def encrypt(q,beta,delta,modulus,scale=1):
    inv=pow(scale,-1,modulus)
    return [x%modulus for x in q[:2]]+[
        (inv*(q[i]-beta*q[i-2]-delta))%modulus for i in range(2,len(q))]


def masks_for_seed_class(cipher,beta,modulus,parity,seed,delta=0):
    q=seed%modulus; mask=1<<q
    for i in range(parity+2,len(cipher),2):
        q=(cipher[i]+beta*q+delta)%modulus
        mask|=1<<q
    return mask


def exact_min_fixed_beta(cipher,beta,modulus):
    """Exact min union support for all reset seeds/offsets at fixed beta."""
    beta%=modulus
    if beta!=1:
        # Gauge delta to zero by translating every plaintext state. This
        # translation is shared across both residue classes, and seed loops
        # still cover every translated initial pair exactly.
        even=[masks_for_seed_class(cipher,beta,modulus,0,s,0) for s in range(modulus)]
        odd=[masks_for_seed_class(cipher,beta,modulus,1,s,0) for s in range(modulus)]
        best=None
        for q0,m0 in enumerate(even):
            for q1,m1 in enumerate(odd):
                union=m0|m1; support=union.bit_count()
                if best is None or support<best[0]: best=(support,q0,q1,0,union)
        return {"min_support":best[0],"q0":best[1],"q1":best[2],"delta":0,"mask":best[4],
                "representatives":modulus*modulus}
    # beta=1: a common translation fixes q0=0; q1-q0 is free.
    # Delta is invariant under that gauge, so all M relative seeds × M deltas.
    best=None
    for delta in range(modulus):
        even=masks_for_seed_class(cipher,1,modulus,0,0,delta)
        for q1 in range(modulus):
            odd=masks_for_seed_class(cipher,1,modulus,1,q1,delta)
            union=even|odd; support=union.bit_count()
            if best is None or support<best[0]: best=(support,0,q1,delta,union)
    return {"min_support":best[0],"q0":best[1],"q1_relative":best[2],"delta":best[3],"mask":best[4],
            "representatives":modulus*modulus}


def full_unquotiented_min(cipher,beta,modulus):
    """Oracle retaining every raw q0,q1,delta choice."""
    return min(len(set(decode(cipher,beta,delta,q0,q1,modulus)))
               for q0 in range(modulus) for q1 in range(modulus) for delta in range(modulus))


def all_beta_scan(cipher,modulus,cap):
    rows=[]; cases=0
    for beta in range(modulus):
        row=exact_min_fixed_beta(cipher,beta,modulus)
        cases+=row['representatives']
        rows.append(row['min_support'])
    return {"minimum_by_beta":rows,"cases_checked":cases,
            "feasible_betas":[b for b,x in enumerate(rows) if x<=cap],
            "any_feasible":any(x<=cap for x in rows)}


def rev_relation(c,q,beta,delta,modulus,scale=1):
    """Reversal coverage for beta!=0, with the two boundary outputs trimmed."""
    beta%=modulus
    if beta==0: raise ValueError("beta=0 is not covered by reciprocal reversal")
    inv=pow(beta,-1,modulus)
    reversed_cipher=c[::-1][:-2]
    # s[j] = q_rev[j+2]; this is a length N-2 substream.
    s=q[::-1][2:]
    arev=(-scale*inv)%modulus
    brev=inv
    drev=(-delta*inv)%modulus
    rebuilt=[s[0],s[1]]
    for j in range(2,len(s)):
        rebuilt.append((arev*reversed_cipher[j]+brev*rebuilt[j-2]+drev)%modulus)
    return reversed_cipher,s,rebuilt,arev,brev,drev


def run_controls():
    if sys.flags.optimize!=0: raise RuntimeError("run without optimization")
    # Exhaust every ciphertext sequence and every unquotiented parameter tuple
    # in two tiny primes, comparing minima to the exact gauge-reduced search.
    tiny_counts={}
    for modulus,length in ((3,5),(5,4)):
        streams=0; comparisons=0
        for cipher in itertools.product(range(modulus),repeat=length):
            cipher=list(cipher); streams+=1
            for beta in range(modulus):
                raw=full_unquotiented_min(cipher,beta,modulus)
                reduced=exact_min_fixed_beta(cipher,beta,modulus)['min_support']
                explicit(raw==reduced,f"gauge quotient mismatch M={modulus}, c={cipher}, beta={beta}: {raw}!={reduced}")
                comparisons+=1
        tiny_counts[str(modulus)]={"all_cipher_streams":streams,"beta_comparisons":comparisons}
    # Fixed bounds fixture: each chain separately needs only 2 values, but
    # the union over both chains needs 4 for every seed pair at beta=0.
    fixture=[0,3,0,3,1,4]
    chain_mins=[]
    for parity in (0,1):
        chain_mins.append(min(masks_for_seed_class(fixture,0,5,parity,s).bit_count() for s in range(5)))
    exact_fixture=exact_min_fixed_beta(fixture,0,5)
    explicit(chain_mins==[2,2] and max(chain_mins)==2 and exact_fixture['min_support']==4,
             f"union bound fixture mismatch: {chain_mins}, {exact_fixture}")
    explicit(exact_fixture['min_support']>3,"fixture did not distinguish K=3")
    # Planted positives over M=83, including beta=0 and beta=1 gauge cases.
    rng=random.Random(850603); planted=[]
    for beta,delta,k,n in ((0,22,13,63),(1,17,15,64),(19,32,30,65),(82,5,11,67)):
        q=[rng.randrange(k) for _ in range(n)]
        c=encrypt(q,beta,delta,83)
        row=exact_min_fixed_beta(c,beta,83)
        explicit(row['min_support']<=k,f"planted positive failed: beta={beta}, K={k}, row={row}")
        planted.append({"beta":beta,"delta":delta,"K":k,"length":n,"minimum_support":row['min_support']})
    # Full 83-beta menu count and planted feasibility on one compact example.
    menu=all_beta_scan(encrypt([rng.randrange(9) for _ in range(24)],7,12,83),83,9)
    explicit(menu['cases_checked']==83**3==571787,"83-beta representative count mismatch")
    explicit(7 in menu['feasible_betas'],"planted beta absent from complete menu")
    # Reciprocal reversal identity for beta!=0. The exact reverse output is
    # the reversed plaintext with two tail states omitted; do not assert beta=0.
    reversal=[]
    for beta,delta,scale in ((1,13,1),(9,22,1),(82,7,41)):
        q=[rng.randrange(20) for _ in range(51)]
        c=encrypt(q,beta,delta,83,scale)
        rc,s,rebuilt,ar,br,dr=rev_relation(c,q,beta,delta,83,scale)
        explicit(rebuilt==s,"reciprocal reversal recurrence mismatch")
        explicit(len(set(s))<=len(set(q)),"reversal trim increased plaintext support")
        explicit(br==pow(beta,-1,83) and ar==(-scale*pow(beta,-1,83))%83,
                 "reversal parameter transform mismatch")
        reversal.append({"beta":beta,"scale":scale,"reverse_scale":ar,"reverse_beta":br,
                         "trimmed_reverse_length":len(s)})
    return {"status":"PASS","tiny_unquotiented_oracles":tiny_counts,
            "union_bounds_fixture":{"M":5,"beta":0,"chain_minima":chain_mins,
                                     "old_max_chain_bound":max(chain_mins),
                                     "exact_union_minimum":exact_fixture['min_support'],"excluded_cap":3},
            "mod83_planted_positives":planted,
            "complete_mod83_beta_scan_cases":menu['cases_checked'],
            "complete_menu_feasible_beta_count":len(menu['feasible_betas']),
            "reciprocal_reversal_controls":reversal,
            "beta0_reversal_claimed":False,"actual_input_read":False}


if __name__=='__main__':
    import json
    print(json.dumps(run_controls(),indent=2))

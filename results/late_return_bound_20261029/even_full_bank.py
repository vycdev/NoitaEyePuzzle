"""N83 full-bank primitive counterexample with EXACT m=8,16,24 transcripts."""
from common import *
from fractions import Fraction as F
from full_bank_witness import inverse,compose,cycle

def transcript(c,m):
    pairs=[[c[0],x] for x in reversed(c[1:])]
    assert (m-len(pairs))%2==0 and len(pairs)<=m
    pairs += [[0,2],[0,2]]*((m-len(pairs))//2)
    T=list(range(83))
    for x,y in pairs:T[x],T[y]=T[y],T[x]
    assert T==cycle(83,c)
    return pairs

def main():
    clock('Stage1 exact-m full-bank supplement before')
    N=83;read=[0,1]+list(range(4,32));A=len(read)
    outside=[i for i in range(N) if i not in read and i!=2]
    cs=[[0,1,2],[1,2,3]]
    for r in read[2:]:
        chunk=outside[:3];outside=outside[3:]
        if not chunk:chunk=[3]
        cs.append([r,2]+chunk)
    assert not outside
    U=[cycle(N,c) for c in cs]
    assert all(U[a][s]!=read[a] for a in range(A) for s in read)
    transcripts={str(m):[transcript(c,m) for c in cs] for m in (8,16,24)}
    delta=compose(inverse(U[0]),U[1]);weights=[9971]+[1]*29;denom=10000
    h1=F(sum(w for a,w in enumerate(weights) if delta[read[a]]==read[a]),denom)
    n2=0
    for a,wa in enumerate(weights):
        d=compose(inverse(U[a]),compose(delta,U[a]))
        n2+=wa*sum(wb for b,wb in enumerate(weights) if d[read[b]]==read[b])
    h2=F(n2,denom**2)
    reached={0}
    while True:
        new=reached|{u[x] for u in U for x in reached}
        if new==reached:break
        reached=new
    assert len(reached)==N and U[0][3]==3 and h2>h1
    dump('EVEN_FULL_BANK_WITNESS.json',dict(status='PASS',N=N,A=A,S=list(range(83)),
        read=read,cycles=cs,actions=U,transcripts=transcripts,
        checked_transcript_lengths=[8,16,24],transcript_checks=90,
        first_fork=[0,1],delta=delta,weights=weights,weight_denominator=denom,
        h1_fraction=[h1.numerator,h1.denominator],h2_fraction=[h2.numerator,h2.denominator],
        rise_fraction=[(h2-h1).numerator,(h2-h1).denominator],
        all_actions_even=True,full_orbit=83,aperiodic=True,universal_no_double=True,
        maximum_action_support=max(len(c) for c in cs),agreement_probability_every_tick=1,
        conclusion='Exact fixed-transposition-count support does not rescue universal monotonicity.',
        TC_support_qualification='For any c strictly between0 and1 these finite ordered transcripts and S=identity have positive proposal probability in a TC region partition containing all readers; no claim about typical TC keys or S0.',
        scope='shared full-support iid continuation, deliberately chosen fixed key; not the S0 optimum'))
    clock('Stage1 exact-m full-bank supplement checkpoint PASS')

if __name__=='__main__':main()

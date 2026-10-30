import collections,itertools
import counters as C
from physical import verify

def runs(S):
    lens=[];ret=0
    for a,b in itertools.combinations(S,2):
        d=C.lcp(a,b);length=0
        for lag in range(1,66):
            hit=lag<=64 and 0<d<min(len(a),len(b)) and d+lag<min(len(a),len(b)) and a[d+lag]==b[d+lag]
            if hit:length+=1;ret+=1
            elif length:lens.append(length);length=0
    return dict(Lmax=max(lens,default=0),N4=sum(n>=4 for n in lens),N8=sum(n>=8 for n in lens),RF_numerator=sum(n for n in lens if n>=2),RF_denominator=ret,RF=sum(n for n in lens if n>=2)/ret if ret else None)
def score(q):
    S=q['S'];H=q['H'];assert tuple(map(len,S))==C.LENGTHS
    assert all(type(v)is int and 0<=v<83 for s in S for v in s)
    assert tuple(C.lcp(a,b) for a,b in itertools.combinations(S,2))==C.PREFIX
    z=C.scalar_count(S,H);z.update(C.structure_count(S,H));z.update(C.lag_count(S));z.update(runs(S))
    independent=C.independent_returns(S);assert independent['lag_counts']==z['lag_counts'] and independent['opportunities']==z['opportunities']
    assert z['RF_denominator']==sum(z['lag_counts'])
    z.update({k:q[k] for k in ('id','trial','stage','language','book','control')});return z
def null_verify(q,p):
    P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i,(s,t) in enumerate(zip(q['S'],p['S'])):
        opening=max(C.lcp(t,v) for j,v in enumerate(p['S']) if j!=i)
        assert collections.Counter(s)==collections.Counter(t) and s[:opening+1]==t[:opening+1]
        assert all(x!=y for x,y in zip(s,s[1:]))
    for h in p['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]

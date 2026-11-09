"""Independent replay before using sharper TC action-support cuts in the tail."""
from tk1231_fastclosure import *
defs('scripts/tk1229_oracle.py',{'brute_legal'},globals())
def main():
    clock('minimal_support_control',True);rows=[]
    for i in range(30):
        rng=random.Random(4123200000+i);n=3;ws=[dict(i=0,start=0,j=1,other_start=0,length=3),dict(i=0,start=1,j=1,other_start=1,length=2)]
        if i%3==0:ws.append(dict(i=1,start=0,j=0,other_start=1,length=2))
        obs=[[(rng.randrange(n),rng.randrange(n)) for _ in range(w['length'])] for w in ws];pool=sorted({(w['j'],w['other_start']+t) for w in ws for t in range(w['length'])});expected=next(k for k in range(len(pool)+1) if any(brute_legal(obs,v,ws,n) for v in itertools.combinations(pool,k)));r=solve(obs,pool,15,windows=ws,n=n);assert r['k_min']==expected;rows.append(dict(case=i,minimum=expected,seconds=r['seconds']))
    replay=[];old=read(ROOT/'results/tknear_1229_20261109/PILOT1229.json')['rows'];final={r['tag']:r for r in read(R/'REPLAY1231.json')['rows']}
    for q in old:
        tag=f"prior_{q['pool']}_{q['language']}_{q['count']}_{q['i']}";obs=read(ROOT/q['input']['path'])['obs'];rr=solve(obs,POOLS[q['pool']],8,known=q['planted_V']);assert rr['k_min']==final[tag]['minimum'];replay.append(dict(tag=tag,minimum=rr['k_min'],seconds=rr['seconds']))
    dump('FAST_SUPPORT_CHECK1231',dict(utc=utc(),status='PASS',code=pin(ROOT/'scripts/tk1231_fastclosure.py'),oracle_cases=30,replayed_cases=80,oracle=rows,replay=replay,proof='Equal letter u gives the observed partial map at chartu. Forward lifting to chartt requires exactly actionsu..t-1; backward lifting uses actionst..u-1 plus the equal observed letteru. Support is therefore[min(t,u),max(t,u+1)). Same equations and release semantics as the frozen solver; only necessary cut supports shrink. No original pilot regrading, no Eye or parent.'))
    checkpoint('tail minimal-support cut equivalence controls')
if __name__=='__main__':main()

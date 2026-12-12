"""Full-size diagnostic with a forced clash and a sparse-support proof."""
import json
from inputs import WORK,OUT
from solver import physical,Chart,Contradiction
from cl1479_model import emit
from cl1479_controls import independent_emit
N=83
def bank(*head):
    return [list(head)+[s for s in range(N) if s not in head][:27-len(head)],
            [list(range(N)) for _ in range(27)]]

def complete(lines,bs,ms):
    deck=[None]*N
    for i,(plain,m) in enumerate(zip(lines,ms,strict=True)):
        readers,rows=bs[i%len(bs)]
        for t,(a,g) in enumerate(zip(plain,m,strict=True)):
            s=(readers[a]-t)%N
            assert deck[s] in (None,g)
            deck[s]=g
    spare=iter(sorted(set(range(N))-set(deck)))
    deck=[next(spare) if g is None else g for g in deck]
    for i,(plain,m) in enumerate(zip(lines,ms,strict=True)):
        assert independent_emit(plain,deck,*bs[i%len(bs)])==m
    return dict(deck=deck,banks=bs)

def support(job):
    (x,y),(a,b)=job['messages'],job['known']
    first=next((i for i,(u,v) in enumerate(zip(x,y)) if u!=v),min(len(x),len(y)))
    # A and B here refer to paths, not letters. For equal actions the set
    # of misaligned physical glyphs is invariant. Otherwise each path may
    # introduce <=4. At equal-letter reads both outputs must lie in this set
    # whenever unequal. Reset at the last guaranteed shared state.
    cap=0
    exposed=set()
    runs=[]
    for i in range(first,min(len(x),len(y))):
        if a[i] is not None and a[i]==b[i]:
            if x[i]!=y[i]:exposed.update((x[i],y[i]))
            runs.append([i,len(exposed),cap])
        else:
            cap=min(N,cap+8)
            exposed=set()
    return dict(common=first,steps=runs,refute=any(m>c for _,m,c in runs))

def direct(job):
    try: Chart(job['messages'],job['known'],N,27)
    except Contradiction as e: return str(e)
    return 'open'

def trial(early):
    true=[0,1]*12+[0]
    false=[0]*13+[1]*12
    prefix=[2]*28
    key=bank(0,25,24,53)
    plain=[prefix+true,prefix+[3 if early else 0]+true]
    m=[emit(line,list(range(N)),*key) for line in plain]
    def make(phrase):
        return dict(n=N,alphabet=27,messages=m,known=[[None]*i+phrase for i in (28,29)])
    good,bad=make(true),make(false)
    w=complete(plain,[key],m)
    assert w['deck']==list(range(N)) and physical(good,w)==107
    assert not support(good)['refute']
    assert all(len(set(row))==len(row) for row in m)
    split=[bank(81,80,24),bank(25,24,81,53)]
    z=complete([prefix+false,[1]*28+[3 if early else 2]+false],split,m)
    assert physical(bad,z)==107
    for row in m:
        local=complete([false],[split[0]],[row[-25:]])
        assert physical(dict(n=N,alphabet=27,messages=[row[-25:]],known=[false]),local)==25
    checks=[]
    for j in [bad,bad|{k:bad[k][::-1] for k in ('known','messages')}]:
        summary=support(j)
        assert summary['common']==28+int(not early) and summary['refute']
        if not early: assert direct(j)!='open'
        # Independent check via the permutation on glyph labels: every
        # nontrivial edge forces both of its endpoints into the support.
        u,v=j['messages']
        mapping=dict(zip(u[29:41],v[29:41],strict=True))
        assert len(mapping)==12 and not set(mapping)&set(mapping.values())
        assert len(set(mapping)|set(mapping.values()))>8*int(early)
        checks.append(dict(chart=direct(j),support=summary,forced_support=24))
    return dict(checks=checks,true_characters=107,split_characters=107,local_characters=50)

if __name__=='__main__':
    data=json.loads((WORK/'jobs.json').read_text())
    out=dict(original=trial(False),earlier=trial(True),
             panel={l:support(j) for l,j in data.items()})
    (OUT/'fork.json').write_text(json.dumps(out,indent=1)+'\n')

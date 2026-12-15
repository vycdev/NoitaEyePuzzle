"""Minimum edits forced by SD ranks and offset coincidences, with arbitrary Q."""
from time import process_time
from core import (RULES, L, base, old, prepare, keyed, rng, clock, encode, digits, historic, save)
from run import packets

MODES = ('visits',)+RULES+('clear',)


def rank(c,w,hi):
    f = c.frame
    prev = c.B[0] if f==1 else w[2]
    z = w[f:hi+1]
    y = base.index_seq(c.B,z,prev)
    assert y==[list(g for g in c.B if g!=p).index(v) for p,v in zip([prev]+z,z)]
    return y


def comparison(c,u,v,t0):
    lists = []
    for z in (u,v):
        prior = [[] for _ in range(83)]
        when = [()]
        for t,g in enumerate(z[:-1],1):
            when.append(tuple(prior[g]))
            prior[g].append(t)
        lists.append(when)
    eq = [a==b for a,b in zip(*lists)]
    assert eq==[True]+[[h for h in range(i) if u[h]==u[i]]==
                       [h for h in range(i) if v[h]==v[i]] for i in range(len(u)-1)]
    yield 'visits',eq[t0:]
    for mode in RULES:
        left = digits(c,u,mode)
        right = digits(c,v,mode)
        assert left==historic(c,u,mode) and right==historic(c,v,mode)
        actual = [a==b for a,b in zip(left,right)]
        assert all(not x or y for x,y in zip(eq,actual))
        yield mode,actual[t0:]
    yield 'clear',[True]*(len(u)-t0)


def solve(c,a,b,lo,hi):
    f = c.frame
    assert a[f:lo]==b[f:lo] and a[lo]!=b[lo]
    same = [x==y for x,y in zip(rank(c,a,hi),rank(c,b,hi))][lo-f:]
    bounds = {}
    for mode,offset in comparison(c,a[f:hi+1],b[f:hi+1],lo-f):
        assert len(offset)==len(same) and offset[0] and not same[0]
        # States 0 and 1 mean same and different letters at the last event.
        dp = [0,999]
        hits = []
        for i,(agree,equal) in enumerate(zip(offset,same),lo):
            dp = [min(dp[p]+x for p in (0,1) if p or not agree or x!=equal)
                  for x in (0,1)]
            if agree and not equal and (not hits or hits[-1]<i-1):
                hits.append(i)
        assert hits[0]==lo and len(hits)==min(dp)
        assert all(i-1 in hits or not agree or (i in hits)!=equal
                   for i,(agree,equal) in enumerate(zip(offset,same),lo))
        bounds[mode] = len(hits)
    assert all(bounds['visits']<=bounds[rule]<=bounds['clear'] for rule in RULES)
    return [bounds[key] for key in MODES]


def practice():
    book = base.book('FI30')
    for cid in (6,7):
        c = old.cell(cid)
        for rule in RULES:
            r = rng('rejoin',cid,rule)
            pi = keyed(c,L.KEYS[0])
            head = [base.C0[0],66,5][:c.frame]
            for i in range(3):
                start = r.randrange(len(book)-64+1)
                js = L.text_letters(c,book[start:start+64])
                other = js.copy()
                other[20] = (other[20]+r.randint(1,29))%30
                a,b = [encode(c,head,c.A,pi,rule,x) for x in (js,other)]
                result = solve(c,a,b,c.frame+20,len(a)-1)
                assert result[0]==result[MODES.index(rule)]==1


def evaluate(group):
    out = {}
    for name,w,decks in packets(group):
        for cid in (6,7,20,21,38,39):
            c = L.Cell(cid,decks)
            tag = f'{name}_{cid}'
            if c.frame==1 and w[0][1]==c.B[0]:
                out[tag] = 'barred'
                continue
            out[tag] = [solve(c,w[0],w[1],25,55),solve(c,w[6],w[8],21,42)]
    return out


if __name__=='__main__':
    start = clock()
    cpu = process_time()
    prepare()
    practice()
    prepare(True)
    out = dict(modes=MODES,practice=36,null=evaluate('null'))
    out['comparisons'] = process_time()-cpu
    cpu = process_time()
    out.update(eyes=evaluate('eyes'))
    out.update(eye_cpu=process_time()-cpu,start=start,end=clock())
    assert max(out['eye_cpu'],out['comparisons'])<5
    save('rankbound',out)
    print(out['eyes'])

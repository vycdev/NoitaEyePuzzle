"""Linear consequences with arbitrary common binary clock schedule."""
from replay import *
from itertools import combinations
from functools import reduce
from operator import xor
from hashlib import sha256

bits = lambda x: bin(x).count('1')
all_bodies = sorted({i for i,t in sites})
all_labels = {glyph[p] for p in sites}


def reduce_rows(rows):
    pivots = {}
    for value in rows:
        while value:
            i = value.bit_length()-1
            if i not in pivots:
                pivots[i] = value
                break
            value ^= pivots[i]
    return pivots


def residual(value,pivots):
    # Independent low pivot reduction by equation-space column vectors
    while value:
        flag = value&-value
        if flag not in pivots:
            break
        value ^= pivots[flag]
    return value


def columns(eq):
    cols = defaultdict(int)
    for i,r in enumerate(eq):
        while r:
            key = r&-r
            cols[key.bit_length()-1] |= 1<<i
            r ^= key
    basis = {}
    ranks = []
    for group in (sorted(j for j in cols if j>=83),list(range(83))):
        for j in group:
            y = residual(cols[j],basis)
            if y:
                basis[y&-y] = y
        ranks.append(len(basis))
    return cols,ranks


def model(ids,p=1,clock=True,slope=False):
    for k in ids:
        a,b = coords[k]
        i,s = a
        j,t = b
        r = (1<<glyph[a])^(1<<glyph[b])
        if clock:
            r ^= (1<<(83+s))^(1<<(83+t))
        if slope:
            r ^= ((s%2)<<(250+i))^((t%2)<<(250+j))
        for w in sorted(events[a,b]):
            pos = s-ws[w-1]['starts'][0]
            assert pos==t-ws[w-1]['starts'][1]
            yield r^(1<<(270+(w-1)*p+pos%p))


def solve_form(eq,labels):
    piv = reduce_rows(eq)
    cols,(aux,total) = columns(eq)
    assert total==len(piv) and aux==sum(i>=83 for i in piv)
    # Back substitution with unconstrained auxiliary variables set to zero.
    expr = {}
    for j in range(83):
        expr[j] = (1<<j) if j not in piv else reduce(xor,(expr[k] for k in range(j) if piv[j]>>k&1),0)
    groups = defaultdict(list)
    for j in sorted(labels):
        groups[expr[j]].append(j)
    basis = [sum(1<<j for j in labels if expr[j]>>i&1) for i in sorted(labels) if i not in piv]
    assert len(basis)==len(labels)-total+aux
    for v in basis:
        a = v
        for j in sorted(piv):
            if j>=83 and bits(a&piv[j])%2:
                a |= 1<<j
        assert all(bits(a&r)%2==0 for r in eq)
        assert not reduce(xor,(col for j,col in cols.items() if a>>j&1),0)
    return dict(rank=total,aux_rank=aux,dim=len(basis),groups=list(groups.values())),basis


def balance(basis,labels):
    m = len(labels)
    # Unused inventory fills the remaining slots. Enumerate by increasing
    # numbers of generators. Certificates store colours, never cipher keys.
    tried = 0
    for n in range(len(basis)+1):
        for subset in combinations(basis,n):
            x = reduce(xor,subset,0)
            tried+=1
            if m-42<=bits(x)<=41:
                return True,tried,[j for j in sorted(labels) if x>>j&1]
            if tried>=1000000:
                return None,tried,None
    return False,tried,None


def analyze(ids,**opts):
    labels = {glyph[p] for k in ids for p in coords[k]}
    eq = list(model(ids,**opts))
    result,basis = solve_form(eq,labels)
    result['balanced'],result['checks'],result['ones'] = balance(basis,labels)
    return result


def synthetic():
    # Keep geometry but generate new labels from balanced classes with a
    # nonconstant clock and body phases, so physical cycles are consistent.
    rng = Random(46305)
    checked = 0
    rejected = 0
    for case in range(24):
        face = rng.sample(range(83),41)
        pool = [[v for v in range(83) if v not in face],face]
        clock = [rng.randrange(2) for _ in range(150)]
        phase = [rng.randrange(2) for _ in range(9)]
        plant = {(i,s):rng.choice(pool[clock[s]^phase[i]]) for i,s in sites}
        x = sum(1<<v for v in face)+sum(v<<(83+j) for j,v in enumerate(clock))
        for w in ws:
            i,j = w['bodies']
            x |= (phase[i]^phase[j])<<(269+w['window'])
        eq = []
        for k,(a,b) in enumerate(coords):
            for r in model([k]):
                eq.append((r>>83<<83)^(1<<plant[a])^(1<<plant[b]))
        assert all(bits(x&r)%2==0 for r in eq)
        info,basis = solve_form(eq,set(plant.values()))
        assert info['dim']>=2 and balance(basis,set(plant.values()))[0]
        checked+=1
        # A dependent occurrence flipped in the augmented system.
        index = next(j for j in range(len(eq)) if len(reduce_rows(eq[:j+1]))==len(reduce_rows(eq[:j])))
        broken = [(r<<1)|(i==index) for i,r in enumerate(eq)]
        assert 0 in reduce_rows(broken)
        assert columns(broken)[1][1]==info['rank']+1
        rejected+=1
    return checked,rejected


def clocks():
    report = dict(pilot=synthetic())
    for name,args in [('common',{}),('slopes',dict(slope=True)),('even_odd',dict(p=2))]:
        r = analyze(range(246),**args)
        report[name] = r
        print(name,r['dim'],sorted(map(len,r['groups']),reverse=True),r['balanced'])
    if report['even_odd']['balanced'] is False:
        for period in range(1,26):
            r = analyze(range(246),p=period)
            print(period,r['dim'],max(map(len,r['groups'])),r['balanced'],r['checks'])
            report[str(period)] = r
    return report


if __name__=='__main__':
    (out/'clocks.json').write_text(json.dumps(clocks(),indent=1)+'\n')

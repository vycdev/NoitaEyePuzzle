"""Generate positive word packets preserving counts, openings and legal seams."""
from time import perf_counter
from collections import Counter
import json
from hashlib import sha256
from binary import deg,solve,mul,gcd,rem,clock
from packet import load,shuffle,rng,legal,menu,alternative
from run import packet,OUT
from replay import step_bits


def code(name):
    w = 9 if 'digits' in name else 7
    tab = []
    for x in range(83):
        fields = [x] if w==7 else [x//25,x//5%5,x%5]
        bits = ''.join(format(y,'07b' if w==7 else '03b')[::-1 if name.endswith('lo') else 1]
                       for y in fields)
        tab.append(int(bits,2))
    return w,tab


def polynomial(R,d,w):
    while True:
        f = (1<<(d-8))|1|R.getrandbits(d-8)
        g = mul(0x105,f)
        if gcd(g,(1<<w)^1)==1:
            assert deg(g)==d
            return g


def match(R,source,name,g,s,t):
    w,tab = code(name)
    view = list(range(1,len(source)))
    if '-R-' in name:
        view.reverse()
    powers = {}
    h = 1
    for i in reversed(view):
        powers[i] = h
        h = rem(h<<w,g)
    base = 0
    for i in view:
        base = rem((base<<w)^tab[source[i]],g)
    target = base^rem(mul(h,s),g)^t
    for trial in range(1,201):
        free = list(range(24,len(source)))
        R.shuffle(free)
        options = [{x} for x in source]+[set()]
        pairs = []
        effects = []
        while len(free)>=2:
            i = free.pop()
            for j in reversed(free):
                if abs(i-j)==1 or source[i]==source[j]:
                    continue
                if source[i] in options[j-1]|options[j+1] or source[j] in options[i-1]|options[i+1]:
                    continue
                free.remove(j)
                options[i].add(source[j])
                options[j].add(source[i])
                pairs.append((i,j))
                effects.append(rem(mul(powers[i]^powers[j],tab[source[i]]^tab[source[j]]),g))
                break
        v,ker = solve(effects,target)
        if v is not None:
            row = source.copy()
            for k,(i,j) in enumerate(pairs):
                if v>>k&1:
                    row[i],row[j] = row[j],row[i]
            return row,[trial,len(pairs),len(pairs)-len(ker),bin(v).count('1')]
    raise RuntimeError(('matching cap',name,g))


def damage(R,rows,tab):
    result = [row.copy() for row in rows]
    j = R.randrange(9)
    row = result[j]
    moves = []
    for i in range(24,len(row)):
        for y in range(83):
            v = tab[row[i]]^tab[y]
            if v and not v&(v-1) and row[i-1]!=y and (i+1==len(row) or row[i+1]!=y):
                moves.append((i,y))
    i,y = R.choice(moves)
    row[i] = y
    assert legal(row)
    return result,[j,i,y]


def test(rows,name,d,i):
    R = rng('legal',i)
    w,tab = code(name)
    g = polynomial(R,d,w)
    s,t = R.randrange(1,1<<d),R.randrange(1,1<<d)
    pos,stats = zip(*(match(R,z,name,g,s,t) for z in shuffle(rows,i,24,'legalbase')))
    assert all(legal(a) and a[:24]==b[:24] and Counter(a)==Counter(b) for a,b in zip(pos,rows))
    neg,change = damage(R,pos,tab)
    intact = list(alternative(pos,name))
    damaged = list(alternative(neg,name))
    assert sum(x!=y for p,q in zip(intact,damaged) for x,y in zip(p,q))==1
    assert all(step_bits(z,g,s)==clock(z,g,s)==t for z in intact)
    assert sum(step_bits(z,g,s)!=t for z in damaged)==1
    a = packet(pos,True)
    b = packet(neg,True)
    assert g in a['arms'][name]['hits']
    return dict(name=name,d=d,g=g,s=s,t=t,stats=stats,change=change,
                digest=sha256(bytes(x for row in pos for x in row)).hexdigest(),
                intact={n:list(r['hits']) for n,r in a['arms'].items() if r['hits']},
                changed={n:list(r['hits']) for n,r in b['arms'].items() if r['hits']})


if __name__=='__main__':
    start = perf_counter()
    _,rows = load()
    cases = []
    for name,bits in menu(rows):
        if name[0]=='B' or 'rank' in name:
            continue
        for d in (8,16,24,32):
            a = test(rows,name,d,len(cases))
            cases.append(a)
            print(name,d,len(a['changed']),perf_counter()-start,flush=True)
    mid = perf_counter()
    null = [packet(shuffle(rows,i,24,'M')) for i in range(199)]
    result = dict(cases=cases,null=null,seconds=[mid-start,perf_counter()-mid])
    (OUT/'legal.json').write_text(json.dumps(result,indent=2)+'\n')

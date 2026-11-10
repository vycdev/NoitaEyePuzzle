"""Fresh public prose, physical puzzle round trips, and edited-copy power."""
from cr1257_exact import *

def corpus(lang):
    return [26 if c==' 'else ord(c)-97 for c in (G/f'{lang}.normalized.txt').read_text().strip()]
def source(ws,base,lang,seed):
    rng=random.Random(seed);c=corpus(lang);d=source_partition(ws,base)
    tree=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
    assert all(d.find(OFF[i]+k)!=d.find(OFF[j]+k)for i,j,k in tree)
    # Condition only the declared source forks, before drawing any puzzle key.
    # No ciphertext, copy detector, or extension outcome selects a source.
    for attempt in range(10000):
        raw=[];offsets=[]
        for n in L:
            s=rng.randrange(len(c)-n);offsets.append(s);raw.extend(c[s:s+n])
        z=[raw[d.find(i)]for i in range(sum(L))];text=[z[o:o+n]for o,n in zip(OFF,L)]
        if all(text[i][:k]==text[j][:k]and text[i][k]!=text[j][k]for i,j,k in tree):
            return text,dict(offsets=offsets,source_draws=attempt+1,exact_opening_forks=36)
    raise RuntimeError('SOURCE_FORK_DRAW_CAP')
def key(kind,seed):
    rng=random.Random(seed);deck=rng.sample(range(N),N);us=[];gen=None
    if kind=='cyclic':gen=rng.sample(range(N),N);oo=order(gen);ee=[rng.randrange(oo)for _ in range(27)];us=[power(gen,e)for e in ee]
    elif kind=='free':us=[rng.sample(range(N),N)for _ in range(27)]
    elif kind=='abelian':
        # A random conjugate of a faithful C2^2 x C3^2 action, repeated
        # on eight4-card and five9-card orbits, plus six fixed sites.
        naming=rng.sample(range(N),N);inv=permutation_inverse(naming)
        for a in range(27):
            shifts=[rng.randrange(2),rng.randrange(2),rng.randrange(3),rng.randrange(3)];p=list(range(N));off=0
            for radix,count in [(2,8),(3,5)]:
                dx,dy=shifts[:2]if radix==2 else shifts[2:]
                for _ in range(count):
                    for x in range(radix):
                        for y in range(radix):p[off+radix*x+y]=off+radix*((x+dx)%radix)+(y+dy)%radix
                    off+=radix*radix
            us.append([naming[p[inv[x]]]for x in range(N)])
        assert commuting(us)
        ee=None
    else:raise ValueError(kind)
    return deck,us,gen,ee if kind=='cyclic'else None
def encode(z,deck,us):
    out=[];states=[]
    for row in z:
        d=deck[:];ct=[];dd=[d[:]]
        for a in row:ct.append(d[3*a]);d=[d[x]for x in us[a]];dd.append(d[:])
        out.append(ct);states.append(dd)
    return out,states
def physical(z,deck,us):
    pushes=[permutation_inverse(u)for u in us];out=[]
    for row in z:
        loc=permutation_inverse(deck);ct=[]
        for a in row:ct.append(loc.index(3*a));loc=[pushes[a][x]for x in loc]
        out.append(ct)
    return out
def glyph_generator(deck,gen):
    inv=permutation_inverse(deck)
    return [deck[gen[inv[x]]]for x in range(N)]
def actual_maps(closed,states):
    ps=[]
    for c in closed['classes']:
        d=states[c['i']][c['s']];e=states[c['j']][c['t']];inv=permutation_inverse(d);p=[e[inv[x]]for x in range(N)]
        for x,y in c['arrows']:assert p[x]==y,'FALSE_CLOSED_ARROW'
        for k in range(c['n']+1):
            d=states[c['i']][c['s']+k];e=states[c['j']][c['t']+k];iv=permutation_inverse(d)
            assert p==[e[iv[x]]for x in range(N)],'MAP_NOT_CONSTANT'
        ps.append(p)
    return ps
def exponent_of(h,p):
    a,m=0,1
    for cy in shape(dict(enumerate(h)))['cycles']:
        loc={x:k for k,x in enumerate(cy)};assert p[cy[0]]in loc
        b=loc[p[cy[0]]];l=len(cy);g=math.gcd(m,l);assert (b-a)%g==0
        z=0 if l//g==1 else ((b-a)//g*pow(m//g,-1,l//g))%(l//g)
        a+=m*z;m=math.lcm(m,l);a%=m
    assert power(h,a)==p
    return a
def coordinates(ws):
    count=collections.Counter((w[b],w[t]+k)for w in ws for b,t in [('i','s'),('j','t')]for k in range(w['n']))
    return dict(inside=sorted(c for c,n in count.items()if n>=2),outside=sorted(c for c,n in count.items()if n==1))
def edit(z,cell,seed):
    rng=random.Random(seed);zz=[r[:]for r in z];b,t=cell;v=rng.randrange(26);v+=v>=zz[b][t];zz[b][t]=v;return zz

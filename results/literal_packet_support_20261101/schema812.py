"""Literal packet validation only; no source generation/member implementation."""
from itertools import combinations
from fractions import Fraction
PAIRS=list(combinations(range(9),2))

def exact_tree(x):
    out=[]
    for i,j in PAIRS:
        k=0
        while k<min(len(x[i]),len(x[j])) and x[i][k]==x[j][k]:k+=1
        out.append(k)
    return out

def validate(p):
    def integer(x):return type(x) is int
    assert p['version'] in ('LPS812-v1','LPS812-v1-ORDER')
    a=p['alphabet'];ns=p['lengths']
    assert integer(a) and a>=2 and len(ns)==9 and all(integer(n) and n>0 for n in ns)
    assert len(p['prefix'])==36 and all(integer(t) and 0<=t<=min(ns[i],ns[j]) for (i,j),t in zip(PAIRS,p['prefix']))
    pn,pd=p['noise_probability'];assert integer(pn) and integer(pd) and 0<pn<pd
    available={tuple(range(9)):-1};used=set()
    for f in p['forks']:
        t,g,ch=f['at'],f['group'],f['children'];key=tuple(g)
        assert integer(t) and key in available and key not in used and t>available[key]
        assert g==sorted(set(g)) and all(0<=i<9 and ns[i]>t for i in g)
        assert 2<=len(ch)<=a and all(c and c==sorted(set(c)) for c in ch)
        assert sorted(i for c in ch for i in c)==g and sum(map(len,ch))==len(g)
        used.add(key)
        for c in ch:available[tuple(c)]=t
    expected=[]
    for i,j in PAIRS:
        splits=[f['at'] for f in p['forks'] if i in f['group'] and j in f['group'] and not any(i in c and j in c for c in f['children'])]
        expected.append(min(splits) if splits else min(ns[i],ns[j]))
    assert expected==p['prefix'],'prefix/tree mismatch'
    opens=[max(v for (i,j),v in zip(PAIRS,p['prefix']) if k in (i,j)) for k in range(9)]
    sites=[[i,t] for i,n in enumerate(ns) for t in range(opens[i]+1,n)]
    assert p['noise_sites']==sites,'noise site list not complete'
    assert sorted(p['copy_order'])==[0,1,2,3]
    if p['version']=='LPS812-v1':assert p['copy_order']==[0,1,2,3]
    sizes=[]
    def words(ws,n):
        assert ws and len(set(map(tuple,ws)))==len(ws)
        assert all(len(w)==n and all(integer(v) and 0<=v<a for v in w) for w in ws)
    for m in p['motifs']:
        size=m['size'];assert integer(size) and size>0 and size not in sizes;sizes.append(size)
        words(m['words'],size);assert len(m['groups'])==2
        for body,g in zip((1,2),m['groups']):
            assert g['body']==body and integer(g['offset']) and g['offset']>0
            assert g['starts'] and len(set(g['starts']))==len(g['starts'])
            assert all(integer(s) and s>opens[body] and s+g['offset']+size<=ns[body] for s in g['starts'])
    assert sizes
    b=p['block_length'];assert integer(b) and b>0 and len(p['edits'])==len(p['forks'])
    for f,e in zip(p['forks'],p['edits']):
        cs=e['children'];assert cs and len(set(cs))==len(cs)
        assert all(integer(c) and 0<=c<len(f['children']) for c in cs)
        assert all(f['at']+1+b<=ns[i] for c in cs for i in f['children'][c]),'edit out of bounds'
        words(e['words'],b)
    return {'opens':opens,'noise_sites':sites}

def output_valid(p,x):
    return (isinstance(x,list) and len(x)==9 and all(isinstance(r,list) and len(r)==n and all(type(v) is int and 0<=v<p['alphabet'] for v in r) for r,n in zip(x,p['lengths'])))

def key(x):return tuple(tuple(r) for r in x)

def fraction_text(x):return f'{x.numerator}/{x.denominator}'

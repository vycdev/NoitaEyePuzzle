"""Minimum base alphabet with unconstrained words. No alphabet names are fitted."""
from marker import *
from functools import lru_cache
ALPHA=c.CDLL(str(BULK/'alpha.dylib'))
ALPHA.minimum.restype=None


def calculate(y,m,rule):
    a,b=(c.c_uint64*87)(),(c.c_uint64*87)()
    ALPHA.minimum(y,len(y),m,c.c_bool(rule.endswith('5')),c.c_bool(rule.startswith('post')),a,b)
    count=dict(count=a[0],digest=list(a[1:3]),signs={str(k):v for k,v in enumerate(a[3:]) if v})
    assert sum(b[:84])==a[0]
    hist={k:v for k,v in enumerate(b[:84]) if v}
    if not hist:return count,dict(hist=hist)
    mask=b[84]+(b[85]<<64)
    signs=sorted(v for v in set(y) if mask>>v&1)
    pairs=witness(y,m,rule,mask,b[86])
    assert len(set(y))-len(signs)-len(pairs)==min(hist)
    return count,dict(hist=hist,signs=signs,finalLength=b[86],pairs=pairs)


def setup(y,m,rule,mask,k):
    suffix=rule.startswith('post')
    mod=5 if rule.endswith('5') else 256
    pos=[i for i,v in enumerate(y) if mask>>v&1]
    if not pos:return True
    widths=[b-a-1 for a,b in zip(pos,pos[1:])]
    lengths=[k]+widths if suffix else widths+[k]
    assert all(1<=n<=m for n in lengths)
    assert all(((y[p]==y[q])==(lengths[i]%mod==lengths[j]%mod) if "free" not in rule else
                lengths[i]!=lengths[j] or y[p]==y[q])
               for i,p in enumerate(pos) for j,q in enumerate(pos))
    assert pos[0]<=(k if suffix else m) and len(y)-pos[-1]-1<=(m if suffix else k)
    return pos[0]<(k if suffix else m)


def witness(y,m,rule,mask,k):
    room=setup(y,m,rule,mask,k)
    vertices=frozenset(v for v in y if not mask>>v&1)
    edges=[]
    for f in sorted(vertices):
        if f==y[0] and not room:continue
        for b in sorted(vertices-{f}):
            if all(y[i-1]==b for i in range(1,len(y)) if y[i]==f):
                edges.append((f,b))
    @lru_cache(None)
    def best(left):
        avail=[(a,b) for a,b in edges if a in left and b in left]
        if not avail:return ()
        active=frozenset(v for pair in avail for v in pair)
        if active!=left:return best(active)
        component={min(left)}
        while True:
            new=component|{v for edge in avail if component.intersection(edge) for v in edge}
            if new==component:break
            component=new
        if component!=left:return best(frozenset(component))+best(left-component)
        v=Counter(v for pair in avail for v in pair).most_common(1)[0][0]
        return max([best(left-{v})]+[(pair,)+best(left-set(pair))
                    for pair in avail if v in pair],key=len)
    pairs=dict(best(vertices))
    # Decode just anonymous base indices, then regenerate the parity bits.
    prior=y[0] in pairs
    base=pairs.get(y[0]) if prior else None
    run=int(prior)
    reverse={v:k for k,v in pairs.items()}
    for v in y:
        if mask>>v&1:
            base=None
            run=0
        else:
            b=pairs.get(v,v)
            run=run+1 if b==base else 1
            base=b
            assert v==(reverse[b] if run%2==0 else b)
    return sorted(pairs.items())


def enumerate_letters(y,m,rule,mask,k):
    # Independent tiny oracle. Enumerate restricted-growth base strings then
    # compare the full induced equality pattern, including crop-start parity.
    room=setup(y,m,rule,mask,k)
    slots=[i for i,v in enumerate(y) if not mask>>v&1]
    def visit(i,used,last,run,codes):
        if i==len(slots):return used
        j=slots[i]
        if j and mask>>y[j-1]&1:last=None
        answer=100
        for v in range(used+1):
            t=run+1 if last==v else 1
            code=(v,t%2)
            if all((y[j]==y[h])==(code==a) for h,a in zip(slots,codes)):
                answer=min(answer,visit(i+1,max(used,v+1),v,t,codes+[code]))
        return answer
    bound=visit(0,0,None,0,[])
    if room and slots[0]==0:bound=min(bound,visit(0,1,0,1,[]))
    return bound


def tiny_alpha():
    count=0
    for n in range(3,8):
        for row in product(range(3),repeat=n):
            if any(a==b for a,b in zip(row,row[1:])):continue
            y=bytes(row)
            for rule in RULES:
                m=n-1
                expected=Counter(enumerate_letters(y,m,rule,mask,k) for mask,k in paths(y,m,rule,True)[1])
                assert calculate(y,m,rule)[1]['hist']==expected
                count+=1
    return count


if __name__=='__main__':
    t=perf_counter()
    small=tiny_alpha()
    print('tiny',small,flush=True)
    packet,_=eyes()
    data={}
    for lang in LANGS:
        m=15 if lang=='EN' else 20
        info={}
        for rule in RULES:
            rows=[calculate(y,m,rule) for y in packet]
            info[rule]=rows
            print(lang,rule,[min(v['hist'],default=None) for _,v in rows],perf_counter()-t,flush=True)
        data[lang]=info
    reference=json.loads((OUT/'markers.json').read_text())['results']
    for lang,info in data.items():
        for rule,rows in info.items():
            assert [a for a,b in rows]==reference[lang][rule]
    dump('alphabet.json',dict(tiny=small,results=data,seconds=perf_counter()-t))

"""Two independent triangle traversals and Boolean alphabet tests only."""
from itertools import product, permutations
from functools import lru_cache
import math, json, time
import trial570 as t
import replay, power, directions as d

@lru_cache(None)
def path(n,axis,side):
    desc,reverse,alternate=side
    groups={}
    r=0
    for i in range(n):
        if i==(r+1)*(r+2)//2: r+=1
        c=i-r*(r+1)//2
        g={'R':r,'C':c,'D':r-c}[axis]
        groups.setdefault(g,[]).append(i)
    order=[]
    for j,g in enumerate(sorted(groups,reverse=desc)):
        block=groups[g]
        order.extend(block[::-1] if reverse^(j%2 and alternate) else block)
    return order

@lru_cache(None)
def sorted_cells(n,axis,side):
    desc,reverse,alternate=side
    items=[]
    for i in range(n):
        y=(math.isqrt(8*i+1)-1)//2
        x=i-y*(y+1)//2
        items.append((y,x) if axis=='R' else (x if axis=='C' else y-x,y))
    highest=max(u for u,v in items)
    def key(i):
        u,v=items[i]
        j=highest-u if desc else u
        return (j,-v if (reverse+alternate*j)%2 else v)
    return sorted(range(n),key=key)

def maps(n,a,b,f,g):
    fill=path(n,a,f)
    read=path(n,b,g)
    ix={cell:i for i,cell in enumerate(read)}
    forward=tuple(ix[c] for c in fill)
    inverse=[sorted_cells(n,a,f).index(c) for c in sorted_cells(n,b,g)]
    assert sorted(forward)==list(range(n)) and all(forward[i]==j for j,i in enumerate(inverse))
    return forward

def score(x,forward,k,wire,sign,chars,lookup):
    peak=run=bad=0
    for i,j in enumerate(forward):
        s=sign*(ord(k[(j if wire else i)%len(k)])-65)
        if t.A[(x[j]-s)%83] in chars:
            run+=1
            peak=max(peak,run)
        else:
            run=0
            bad+=1
    inverse=[0]*len(x)
    for i,j in enumerate(forward): inverse[j]=i
    flags=['1']*len(x)
    for j,i in enumerate(inverse):
        if x[j] not in lookup[k[(j if wire else i)%len(k)]]:
            flags[i]='0'
    assert bad==flags.count('0') and peak==max(map(len,''.join(flags).split('0')))
    return peak,bad

def controls(xmap,k,wire,sign,v):
    # First legal opening strip, rest random legal wire. Full-length
    # natural windows can be incompatible with some adjacent routes.
    n=len(xmap)
    rand=t.rng('axes',n)
    for s in range(len(v)-39):
        x=[None]*n
        for i,j in enumerate(xmap[:40]):
            x[j]=(v[s+i]+sign*t.A.index(k[(j if wire else i)%len(k)]))%83
        if not any(a==b and a is not None for a,b in zip([66]+x,x)): break
    else: raise ValueError('no strip')
    while True:
        y=[rand.randrange(83) if z is None else z for z in x]
        if t.old.legal(y): return y

def main():
    before=time.monotonic()
    xs=replay.source()
    assert tuple(map(len,xs))==power.LENGTHS
    conventions=list(product([False,True],repeat=3))
    distinct=set()
    found=0
    stats={}
    verses=[v for _,v in power.texts()]
    plants=0
    for a,b in permutations('RCD',2):
        for f,g in product(conventions,repeat=2):
            allmaps=tuple(maps(len(x),a,b,f,g) for x in xs)
            if a=='R' and b in 'CD' and not any(f) and not any(g[:2]):
                for x,m in zip(xs,allmaps): assert list(m)==t.inverse(len(x),b+'~'*g[2])
                found+=1
            if allmaps in distinct: continue
            distinct.add(allmaps)
            for tag,chars in d.alphabets.items():
                for sign,wire in product([1,-1],[False,True]):
                    label=tag+('out' if wire else 'in')+str(sign)
                    st=stats.setdefault(label,dict(tests=0,peak=0,triple=0,least=1018,at24=0))
                    lookup={c:{(t.A.index(v)+sign*t.A.index(c))%83 for v in chars}
                            for c in set(''.join(t.keys))}
                    for k in t.keys:
                        scores=[score(x,m,k,wire,sign,chars,lookup) for m,x in zip(allmaps,xs)]
                        p,q=zip(*scores)
                        triple=sorted(p)[-3]
                        st['tests']+=1
                        st['peak']=max(st['peak'],max(p))
                        st['triple']=max(st['triple'],triple)
                        st['least']=min(st['least'],sum(q))
                        st['at24']+=int(triple>=24)
                        if tag=='L':
                            m=allmaps[plants%9]
                            y=controls(m,k,wire,sign,verses[(plants//9)%2])
                            assert score(y,m,k,wire,sign,chars,lookup)[0]>=40
                            plants+=1
    assert found==4
    report=dict(conventions=384,distinct=len(distinct),cells=stats,plants=plants,seconds=time.monotonic()-before)
    print(report)
    (t.out/'axes.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__': main()

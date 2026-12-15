"""Practice-only existence of all-different, bit-preserving whole-word choices."""
from collections import Counter
import math
from time import perf_counter
import sys
import numpy as np
from natural import source
from shared import B, rng, gen


def make(lang, locations=None):
    s,meta = source(lang)
    rules = []
    for side in s.windows:
        group = Counter()
        pres = {d for c,k in side.edits for d in range(c,c+k)}
        offset_map = {}
        for offset,(left,cols) in enumerate(side.windows):
            if any(left[i-17]==s.space[0] for i in pres):
                continue
            j = 17
            plan = []
            for token,(opts,cdf) in zip(left[:-1].split(s.space),cols):
                diff = [i for i in range(len(token)) if j+i in pres]
                if diff:
                    ok = set()
                    for w in opts:
                        if all(w[i]!=token[i] for i in diff):
                            ok.add(tuple(sorted({tuple(sorted((token[i],w[i]))) for i in diff})))
                    if not ok:
                        break
                    plan.append(tuple(sorted(ok)))
                j+=len(token)+1
            else:
                item = tuple(sorted(set(plan)))
                group[item]+=1
                offset_map.setdefault(item,[]).append(offset)
        if locations is not None:
            locations.append(offset_map)
        rules.append(group)
    return s,rules


def sizes(groups):
    unique = {cl for group in groups for plan in group for cl in plan}
    letters = Counter(x for cl in unique for rule in cl for e in rule for x in e)
    return dict(capable=[r.total() for r in groups],plans=[len(r) for r in groups],
                words=len(unique),options=sum(map(len,unique)),letters=len(letters)),letters


def planes(n):
    arr = np.arange(1<<n,dtype=np.uint32)
    return [int.from_bytes(np.packbits((arr>>i)&1,bitorder='little'),'little') for i in range(n)]


def add(bits,v,j=0):
    while v:
        if j==len(bits):
            bits.append(v)
            break
        v,bits[j] = bits[j]&v,bits[j]^v
        j+=1


def direct(s,assignment):
    result=[]
    for panel in s.windows:
        changed={i-17 for c,k in panel.edits for i in range(c,c+k)}
        good=0
        for left,cols in panel.windows:
            if any(left[i]==s.space[0] for i in changed):
                continue
            p=0
            for w,(options,cdf) in zip(left[:-1].split(s.space),cols):
                if not any(all((u!=v)==(p+j in changed) and assignment[u]==assignment[v]
                               for j,(u,v) in enumerate(zip(w,t))) for t in options):
                    break
                p+=len(w)+1
            else:
                good+=1
        result.append(good)
    return result


def exact(groups,nbase,rng_checks,s=None,limit=300,hook=None):
    start=perf_counter()
    meta,letters=sizes(groups)
    order = [k for k,v in letters.most_common()]
    if not order:
        return dict(**meta,joint=0,average=0)
    active=order[1:]
    k=min(19,len(active))
    blocks=1<<(len(active)-k)
    low = dict(zip(active,planes(k)))
    low[order[0]]=0
    universe=(1<<(1<<k))-1
    edges={e for group in groups for plan in group for cl in plan for choice in cl for e in choice}
    clauses={cl for group in groups for plan in group for cl in plan}
    def condition(terms,eq,output):
        for term in terms:
            match=universe
            for e in term:
                match &= eq[e]
                if not match:
                    break
            output |= match
            if output==universe:
                break
        return output
    fixed={e:universe^(low[e[0]]^low[e[1]]) for e in edges if e[0] in low and e[1] in low}
    base={}
    for cl in clauses:
        simple,extra=[],[]
        for choice in cl:
            if all(e in fixed for e in choice):
                simple.append(choice)
            else:
                extra.append(choice)
        base[cl]=(condition(simple,fixed,0),extra)
    assert sum(map(len,base))<1500000
    total=0
    joint=0
    any_side=[0,0]
    single=[0,0]
    checked=0
    for hi in range(blocks):
        if perf_counter()-start>limit:
            raise TimeoutError
        val=dict(low)
        val.update({t:(universe if hi>>i&1 else 0) for i,t in enumerate(active[k:])})
        eq=dict(fixed)
        for e in edges-fixed.keys():
            eq[e]=universe^(val[e[0]]^val[e[1]])
        ok={cl:condition(extra,eq,v) if extra and v!=universe else v for cl,(v,extra) in base.items()}
        arrays=[]
        unions=[]
        for i,group in enumerate(groups):
            vec=[0]*nbase[i].bit_length()
            union=0
            for plan,mult in group.items():
                matches=universe
                for cl in plan:
                    matches &= ok[cl]
                union |= matches
                single[i]+=matches.bit_count()*mult
                for j in range(mult.bit_length()):
                    if mult>>j&1:
                        add(vec,matches,j)
            arrays.append(vec)
            unions.append(union)
            any_side[i]+=union.bit_count()
        if hook is not None:
            hook(order,k,hi,ok,arrays)
        joint+=(unions[0]&unions[1]).bit_count()
        total+=sum((a&b).bit_count()<<(i+j) for i,a in enumerate(arrays[0]) for j,b in enumerate(arrays[1]))
        samples=range(1<<k) if s is None else [rng_checks.randrange(1<<k) for _ in range(2)]
        for lo in samples:
            a = {x:(z>>lo)&1 for x,z in val.items()}
            row=[sum(((v>>lo)&1)<<i for i,v in enumerate(vec)) for vec in arrays]
            if s is None:
                truth=[sum(ct for plan,ct in group.items() if all(
                    any(all(a[x]==a[y] for x,y in choice) for choice in cl) for cl in plan)) for group in groups]
            else:
                truth=direct(s,[a.get(j,rng_checks.randrange(2)) for j in range(len(s.alpha))])
            assert row==truth
            checked+=1
    n=1<<len(active)
    return dict(**meta,n=n,counts=single,bases=nbase,possible=any_side,both=joint,products=total,
                joint=joint/n,average=total/(n*math.prod(nbase)),checked=checked,seconds=perf_counter()-start)


def toys():
    g=rng('choose','tiny')
    for n in range(3,10):
        for _ in range(20):
            def term():
                return tuple(tuple(sorted(g.sample(range(n),2))) for i in range(1+g.randrange(3)))
            def clause():
                return tuple(term() for i in range(1+g.randrange(3)))
            xs = [Counter(tuple(clause() for j in range(1+g.randrange(3))) for i in range(1+g.randrange(6))) for s in range(2)]
            exact(xs,[r.total() for r in xs],g)
    return 140


def sample(groups,nbase,lang):
    g=gen('choice','fallback',lang)
    both=0
    prod=0
    for _ in range(5):
        bits=g.integers(2,size=(B.A[lang],10000),dtype=np.int8)
        val={}
        output=[]
        for group in groups:
            a=np.zeros(10000,np.int64)
            for plan,count in group.items():
                good=np.ones(10000,bool)
                for cl in plan:
                    if cl not in val:
                        admit=np.zeros(10000,bool)
                        for option in cl:
                            v=np.ones(10000,bool)
                            for x,y in option:
                                v&=bits[x]==bits[y]
                            admit|=v
                        val[cl]=admit
                    good&=val[cl]
                a+=good*count
            output.append(a)
        prod += int(output[0]@output[1])
        both += int(((output[0]>0)&(output[1]>0)).sum())
    p=both/50000
    return dict(n=50000,joint=p,average=prod/(50000*math.prod(nbase)),se=math.sqrt(p*(1-p)/50000))


def run(lang):
    t = perf_counter()
    small=toys()
    s,groups=make(lang)
    base=[len(p.windows) for p in s.windows]
    try:
        stats=exact(groups,base,rng('choice','check',lang),s)
        method='exhaustive'
    except TimeoutError:
        stats=sample(groups,base,lang)
        method='sampled'
    print(lang,method,stats,flush=True)
    B.dump('choice_'+lang,dict(method=method,results=stats,tiny=small,seconds=perf_counter()-t))


if __name__=='__main__':
    run(sys.argv[1])

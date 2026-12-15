"""Unknown-center spelling comparison, plus identical farther word sensitivity."""
from collections import Counter
from itertools import product, permutations
from functools import lru_cache
import resource
import subprocess
from pathlib import Path
from local825 import TMP, HERE, OUT
from data815 import L, model, physical, EDGES, CELLS, stream
from search import cap
from packets import Case, SEED, insert
from masks import accepted, independent, word_rows, direct
from charts import tester
from run import Timer
from screen import save
from joint825 import signature
import joint825
import json


def stars(n):
    # For each of four roles choose no change (-1) or its one changed
    # position. If the positions coincide, allow equal or distinct changes.
    for cuts in product(range(-1,n),repeat=4):
        by = {}
        for r,t in enumerate(cuts):
            if t>=0:
                by.setdefault(t,[]).append(r)
        choices = []
        for t,group in by.items():
            sides = set()
            for cls in product(range(len(group)),repeat=len(group)):
                lab = {r:cls[j] for j,r in enumerate(group)}
                sides.add(tuple(int(lab.get(a,-1)!=lab.get(b,-1))<<t for a,b in EDGES))
            choices.append(sides)
        if not choices:
            yield (0,)*6
        else:
            for v in product(*choices):
                yield tuple(map(sum,zip(*v)))


@lru_cache(None)
def classes(col):
    groups = []
    for r in range(4):
        block = 1<<r
        for bit,(i,j) in zip(col,EDGES):
            if not bit and r in (i,j):
                block |= (1<<i)|(1<<j)
        if block not in groups:
            groups.append(block)
    return groups


def radius(row):
    # Only Pareto-minimal costs matter. At each position choose a class
    # to be the spelling center. A fifth letter can only increase errors.
    states = {(0,)*4}
    for t in range(5):
        sets = classes(tuple((v>>t)&1 for v in row))
        new = set()
        for block in sets:
            for d in states:
                new.add(tuple(v+int(not (block>>r)&1) for r,v in enumerate(d)))
        states = {d for d in new if not any(all(a<=b for a,b in zip(e,d))
                                            for e in new if e!=d)}
    return min(map(max,states))


def expanded():
    # Keep the five-bit masks on the nearest word. Extend the unchanged
    # run to the left by five columns for the earlier word and its space.
    c = (HERE/'last.cpp').read_text()
    for x,y in [
        ('[6]','[11]'), ('[11][7]','[11][12]'), ('[18]','[33]'),
        ('row+7','row+12'), ('A+7*i','A+12*i'), ('B+7*j','B+12*j'), ('[5]','[10]'),
        ('diff?5:6','diff?10:11'), ('int start=pos+1;','int start=pos<0?0:pos+6;'),
        ('end=pos;', 'end=pos+5;'), ('unsigned seen','uint64_t seen'),
        ('unsigned todo','uint64_t todo'),('1u<<i','1ull<<i'),('1u<<l','1ull<<l'),
        ('1u<<j','1ull<<j'),('__builtin_ctz(todo)','__builtin_ctzll(todo)')]:
        assert x in c,x
        c = c.replace(x,y)
    (TMP/'long.cpp').write_text(c)
    src = (HERE/'joint825.py').read_text().split('def count_types')[0]
    for x,y in [('HERE/\'last.cpp\'','TMP/\'long.cpp\''), ('last.so','long.so'),
                ('[6:]','[11:]'),('[:6]','[:11]'),('[5]','[10]'),
                ('[i+1 for i in range(4)','[i+6 for i in range(4)'),('5 if last else 6','10 if last else 11')]:
        assert x in src,x
        src = src.replace(x,y)
    g = {}
    exec(compile(src,'long_chart','exec'),g)
    return g['solve'],g['build']()


def controls(solve,f):
    cnt = Counter()
    for lang,act in CELLS:
        for i in range(25):
            n = 1+i%10
            case = Case(lang,act,i,f'{SEED}/star')
            g = stream(*case.args,'edits2')
            segs = [bytearray(case.template) for _ in range(4)]
            for s in segs:
                s[10-n] = case.K-1
                t = g.randrange(n+1)
                if t<n:
                    s[11-n+t] = g.choice([x for x in range(case.K-1) if x!=s[11-n+t]])
            tx = insert(case.base,segs)
            ct = physical(tx,case.key)
            assert ct==model.encode(tx,case.key)
            rows = word_rows(ct,n)
            pat = signature([s[11-n:11] for s in segs])
            assert any(q==pat for q in stars(n))
            for m,(r,u) in zip(pat,EDGES):
                cuts = tuple(k+1 for k in range(n) if m>>k&1)
                assert direct(rows[r],rows[u],cuts)
            cnt['star']+=1
            if i>=6:
                continue
            segs = [bytearray(case.template) for _ in range(4)]
            for r,s in enumerate(segs):
                s[:6] = bytes([case.K-1])+case.template[:5]
                if r:
                    s[10] = g.choice([x for x in range(case.K-1) if x!=segs[0][10]])
                    j = g.randrange(6,10)
                    s[j] = g.choice([x for x in range(case.K-1) if x!=segs[0][j]])
            tx = insert(case.base,segs)
            ct = physical(tx,case.key)
            assert ct==model.encode(tx,case.key)
            pat = signature([s[6:11] for s in segs])
            assert solve(word_rows(ct,10),[pat],f,i==0)[0]=={pat}
            cnt['common']+=1
    return cnt


def run():
    t = Timer()
    solve,f = expanded()
    chk = controls(solve,f)
    out = {}
    for n in range(1,11):
        opts = accepted(word_rows(L.EYES,n),n)
        all_cases = set(stars(n))
        kept = {v for v in all_cases if all(x in allow for x,allow in zip(v,opts))}
        if n==5:
            counts = Counter()
            from_observed = Counter()
            for p in independent(opts):
                r = radius(p)
                assert (r<=1)==(p in kept)
                counts[r]+=1
                from_observed[min(max(x.bit_count() for x,edge in zip(p,EDGES) if i in edge)
                                  for i in range(4))]+=1
        out[n] = dict(tested=len(all_cases),compatible=len(kept),
                      distinct=sum(all(m) for m in kept))
        print(n,out[n],t.end(),flush=True)
    masks = json.loads((OUT/'masks.json').read_text())['allowed5']
    pat = {p for p in independent(masks) if all(m.bit_count()==2 for m in p[:3])}
    rows = word_rows(L.EYES,10)
    frozen = set()
    for p in pat:
        good = True
        for z,(i,j) in zip(p,EDGES):
            cuts = tuple(6+k for k in range(5) if z>>k&1)
            ok = direct(rows[i],rows[j],cuts)
            assert ok==(tester(rows[i],rows[j],0,38)(cuts)==2)
            good &= ok
        if good:
            frozen.add(p)
    joint,sep,sizes = solve(rows,sorted(frozen),f,True)
    result = dict(controls=chk,lengths=out,radius=counts,panel=from_observed,
                  frozen=len(frozen),separate=sep,joint=len(joint),sizes=sizes,timing=t.end())
    save('star',result)
    print(result)


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(590,600))
    run()

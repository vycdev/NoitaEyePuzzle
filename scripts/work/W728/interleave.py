"""One-letter concentration under any reordering of the trits in a 3-code block."""
import itertools as it
import random
from time import perf_counter
import subprocess
import numpy as np
import packing as p
from frequency import sample


def covers(n,width):
    choose=list(it.combinations(range(n),width))
    index={t:j for j,t in enumerate(choose)}
    def rec(left):
        if not left:
            yield []
        else:
            for tail in it.combinations(left[1:],width-1):
                group=(left[0],)+tail
                for a in rec([i for i in left if i not in group]):
                    yield [index[group]]+a
    return np.array(choose),np.array(list(rec(list(range(n)))))


def multiset(width):
    possibilities=list(it.product(range(3),repeat=width))
    return [[i for i,z in enumerate(possibilities) if sorted(z)==list(pat)]
            for pat in it.combinations_with_replacement(range(3),width)]


def optimum(data,triples,tiles,patterns):
    f=np.zeros((len(triples),sum(map(len,patterns))),dtype=np.int16)
    codes=np.zeros((len(triples),len(data)),dtype=np.int32)
    for indices in triples.T:
        codes=codes*3+data.T[indices]
    codes+=np.arange(len(triples))[:,None]*f.shape[1]
    f=np.bincount(codes.ravel(),minlength=f.size).reshape(f.shape)
    best=np.stack([f[:,idx].max(axis=1) for idx in patterns]+[f.max(axis=1)]).astype(np.int16)
    full=sum(best[:,idx] for idx in tiles.T)
    return int(full[:-1].max()),int(full[-1].max())


def small():
    triples,tiles=covers(6,2)
    patterns=multiset(2)
    rng=random.Random(p.SEED)
    for _ in range(24):
        data=np.asarray([rng.choices(range(3),k=6) for i in range(20)])
        best=separate=0
        for perm in it.permutations(range(6)):
            sel=data[:,perm]
            a=sel[:,::2]*3+sel[:,1::2]
            best=max(best,np.bincount(a.ravel()).max())
            separate=max(separate,sum(np.bincount(col).max() for col in a.T))
        assert (best,separate)==optimum(data,triples,tiles,patterns)
    return 24*720


TRIPLES,TILES=covers(12,3)
PATTERNS=multiset(3)
assert len(TILES)==15400 and len(TRIPLES)==220
DIGITS=np.asarray([p.trits(v,4,False) for v in range(81)],dtype=np.int32)


def check(groups):
    packet=''.join(' '.join(map(str,g))+'\n' for g in groups)
    alt=subprocess.check_output([p.TEMP/'project'],input=packet,text=True)
    ref=[tuple(map(int,line.split())) for line in alt.splitlines()]
    result=[]
    codes=np.array(groups)
    for dup in range(81):
        arr=DIGITS[np.where(codes==81,dup,codes)].reshape(-1,12)
        result.append(optimum(arr,TRIPLES,TILES,PATTERNS))
    assert result==ref
    return result


def plants(wires,decks,maps):
    rng=random.Random(p.SEED)
    tests=0
    for (name,start,inv), (lang,text) in it.product(p.CELLS,enumerate(p.books())):
        lengths=[4*((len(m)-start)//3) for m in wires]
        packet=sample(rng,text,lengths)
        abc=rng.sample(p.ALPHA[lang],27)
        perm=rng.sample(range(12),12)
        dup=rng.randrange(81)
        groups=[]
        histogram=np.zeros((4,27),dtype=int)
        for m,s in zip(wires,packet):
            y=[]
            for pos in range(0,len(s),4):
                x=[abc.index(c) for c in s[pos:pos+4]]
                for i,z in enumerate(x):
                    histogram[i,z]+=1
                digits=[d for z in x for d in p.trits(z,3,inv)]
                ordered=[digits[j] for j in perm]
                for i in range(0,12,4):
                    c=p.value(ordered[i:i+4],inv)
                    y.append(maps[name][inv][81 if c==dup and rng.randrange(2) else c])
            w=p.w.enc_sd(decks[name],y,start,m[:start])
            codes=p.apply(p.ranks(decks[name],start,[w])[0],maps[name][not inv])
            groups.extend(zip(*[iter(codes)]*3))
        data=DIGITS[np.where(np.asarray(groups)==81,dup,groups)].reshape(-1,12)
        common,free=optimum(data,TRIPLES,TILES,PATTERNS)
        assert common>=histogram.sum(axis=0).max() and free>=histogram.max(axis=1).sum()
        if tests in (0,1):
            assert (common,free)==check(groups)[dup]
        tests+=1
    return tests


if __name__=='__main__':
    t=perf_counter()
    wires,decks,maps=p.inputs()
    out=dict(tiny=small(),plants=plants(wires,decks,maps))
    print(out,flush=True)
    for k,start,inv in p.CELLS:
        slots=p.ranks(decks[k],start,wires)
        codes=[p.apply(r,maps[k][not inv]) for r in slots]
        groups=[g for r in codes for g in zip(*[iter(r)]*3)]
        tail=sum(len(r)%3 for r in codes)
        counts=check(groups)
        label=f"{k}/c{start}/{'I' if inv else 'Q'}"
        bounds=[max(c)+tail for c in zip(*counts)]
        out[label]=dict(complete=len(groups),tail=tail,bounds=bounds)
        print(label,bounds,flush=True)
    out['seconds']=round(perf_counter()-t,3)
    print(out['seconds'])
    p.save('interleave.json',out)

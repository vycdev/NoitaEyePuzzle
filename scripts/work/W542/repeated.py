"""Count only. At most m labels can come from m symbols per key letter."""
import itertools
import json
import time
from collections import Counter

from grille import KEY, MENU, OUT, encode, legal, matrix, packet, path, verse


def counts(row,route,phase,direction,reset):
    bins = {k:Counter() for k in KEY}
    for b in range(0,len(row),36):
        n = min(len(row)-b,36)
        visits = range(n) if route=='post' else path(route,b//36,n)
        for j,i in enumerate(visits):
            shift = KEY[(phase+direction*(j if reset else b+j))%8]
            bins[shift][row[b+i]] += 1
    return list(bins.values())


def independent(row,route,phase,direction,reset):
    # Scan wires in their original order and get the column of each matrix 1.
    bins = {k:Counter() for k in 'KALEVALA'}
    word = 'KALEVALA'
    word = word[phase:]+word[:phase]
    if direction==-1:
        word = word[0]+word[:0:-1]
    for i,x in enumerate(row):
        b,j = divmod(i,36)
        n = min(36,len(row)-36*b)
        pos = j if route=='post' else matrix(route,b,n)[j].index(1)
        if not reset:
            pos += 36*b
        bins[word[pos%8]][x] += 1
    return list(bins.values())


def cost(bins):
    lists = [sorted(c.values(),reverse=True) for c in bins]
    return (max(map(len,lists)),sum(sum(v[30:]) for v in lists),sum(sum(v[66:]) for v in lists))


def layers(bins):
    out = [0,0,0]
    for c in bins:
        height = Counter(c.values())
        remain = sum(height.values())
        out[0] = max(out[0],remain)
        for j in range(1,max(height,default=0)+1):
            out[1] += max(0,remain-30)
            out[2] += max(0,remain-66)
            remain -= height[j]
    return tuple(out)


def controls():
    offsets = json.loads((OUT/'trial.json').read_text())['plants_EN_FI']
    for lang,stream in enumerate(verse()):
        for s in MENU:
            start = offsets[s][lang]
            text = stream[start:start+135]
            w = encode(text,s)
            assert legal(w,66)
            assert cost(counts(w,'post',0,1,False))[1]==0
            # Find a legal pre-grille sample with the same supplied route.
            for j in range(len(stream)-134):
                v = [(x+KEY[i%8])%83 for i,x in enumerate(stream[j:j+135])]
                w = [(x-KEY[i%8])%83 for i,x in enumerate(encode(v,s))]
                if legal(w,66):
                    break
            else:
                raise RuntimeError(s)
            assert cost(counts(w,s,0,1,False))[1]==0


def run():
    t = time.perf_counter()
    controls()
    rows = packet()[2]
    output = {}
    seen = set()
    for setting in itertools.product(['post']+MENU,range(8),[1,-1],[False,True]):
        a = [counts(row,*setting) for row in rows]
        b = [independent(row,*setting) for row in rows]
        assert a==b
        kind = 'post' if setting[0]=='post' else 'pre'
        seen.add((kind,str(a)))
        for n in [2,3,9]:
            vals = []
            for group in itertools.combinations(range(9),n):
                by_key = [Counter() for _ in range(5)]
                for i in group:
                    for part,total in zip(a[i],by_key):
                        total.update(part)
                val = cost(by_key)
                assert val==layers(by_key)
                vals.append(val)
            tags = [kind]
            if setting==('post',0,1,False):
                tags.append('original')
            for tag in tags:
                dest = output.setdefault(tag+str(n),[])
                dest.extend(vals)
    stats = {}
    for k,data in output.items():
        stats[k] = dict(cases=len(data),minima=list(map(min,zip(*data))),
                        zeros=[sum(v[j]==0 for v in data) for j in (1,2)])
        print(k,stats[k])
    elapsed = time.perf_counter()-t
    print(len(seen),elapsed)
    (OUT/'repeated.json').write_text(json.dumps(dict(stats=stats,distinct=len(seen),seconds=elapsed),indent=2)+'\n')


if __name__=='__main__':
    run()

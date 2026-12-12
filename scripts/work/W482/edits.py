"""Audit class exchanges using unordered blocks of positions."""
from collections import Counter, defaultdict
from itertools import combinations
from tree import OUT, TMP, load, save, w, flatten, replay, inverse, perf_counter
from evaluate import revealed
from local import neighbors
from calibrate import read_physical


def blocks(seq):
    groups = defaultdict(list)
    for i,c in enumerate(seq):
        groups[c].append(i)
    return frozenset(tuple(v) for v in groups.values())


def run():
    t = perf_counter()
    records = []
    for (p,main,key),local in zip(revealed(),load(TMP/'local.json')):
        b = p['menu'][key['index']]
        text = flatten(x[:25] for x in key['words'])
        counts = Counter(text)
        cuts = [max(w.common_prefix(x,y) for y in key['words'] if y!=x) for x in key['words']]
        indices = [i for i in range(225) if i%25>cuts[i//25]]
        original = blocks(text)
        assert original==blocks([26-c for c in p['classes']])
        for a,beta in combinations(counts,2):
            assert original==blocks([a if c==beta else beta if c==a else c for c in text])
        gen = [read_physical(b,inverse(b),p['reset'],x) for x in p['wires']]
        assert original==blocks(flatten(r[1:] for r in gen))
        seen = defaultdict(list)
        for i,j in combinations(indices,2):
            if text[i]==text[j] or counts[text[i]]+counts[text[j]]==2:
                continue
            text[i],text[j] = text[j],text[i]
            chart = blocks(text)
            assert chart!=original
            seen[chart].append([i,j])
            words = [text[k:k+25] for k in range(0,225,25)]
            assert all(w.common_prefix(words[u],words[v])==d for u,v,d in p['depths'])
            text[i],text[j] = text[j],text[i]
        assert [sum(map(len,seen.values())),len(seen)]==main['variants']
        menu = list(neighbors(b))
        hits = []
        for idx,edits in local['wrong']:
            alt = menu[idx]
            rows = [read_physical(alt,inverse(alt),p['reset'],x) for x in p['wires']]
            body = flatten(r[1:] for r in rows)
            assert seen[blocks(body)]==edits
            i,j = edits[0]
            text[i],text[j] = text[j],text[i]
            sites = dict(zip(text,body))
            assert len(set(sites.values()))==len(sites)
            predicted = [[r[0]]+[sites[c] for c in text[k:k+25]] for k,r in zip(range(0,225,25),rows)]
            assert predicted==rows
            replay(alt,p['reset'],p['wires'],predicted)
            text[i],text[j] = text[j],text[i]
            hits.append(dict(index=idx,sites=[x for x in range(83) if alt[x]!=b[x]],edits=edits,
                             used=len(set(flatten(rows))),chart=sites))
        records.append(dict(rune=p['rune'],cuts=cuts,distinct=len(seen),renames=len(counts)*(len(counts)-1)//2,hits=hits))
    save(OUT/'edits.json',dict(records=records,seconds=perf_counter()-t))
    print(sum(x['renames'] for x in records),[x['hits'] for x in records if x['hits']])


if __name__ == '__main__':
    run()

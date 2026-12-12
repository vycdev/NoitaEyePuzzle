"""Re-derive multiplicities from the fork table and test clipped mass by subsets."""
import itertools
import json
import time
from collections import Counter
from functools import lru_cache
from replay_short import replay
from test_screen import D, LANG, L, OUT
from screen import book


def ownership():
    # Earliest panel having the same source occurrence.
    parts = [[] for _ in L]
    for j,n in enumerate(L):
        for pos in range(n):
            i = next((i for i in range(j) if D[i,j]>pos),j)
            parts[i].append(pos)
    assert sum(map(len,parts))==1027
    return parts


def runs(positions):
    # One interval per occupancy layer, allowing overlaps.
    bag = Counter(positions)
    for k in range(1,max(bag.values(),default=0)+1):
        layer = [i for i in sorted(bag) if bag[i]>=k]
        assert len(layer)==layer[-1]+1-layer[0]
        yield layer[0],layer[-1]+1


def verify(text,prior):
    parts = ownership()
    groups = [list(runs([x for x in part if x>=2])) for part in parts]
    alphabet = set(text)
    stats = Counter()
    @lru_cache(None)
    def lower(mask):
        # Direct substring counts, minimizing each layer separately.
        binary = bytes(int(x in mask) for x in text)
        answer = 0
        for j,group in enumerate(groups):
            if j==3:
                continue
            for a,b in group:
                answer += min(binary.count(b'\x01',i+a,i+b) for i in range(len(text)-L[j]+1))
        return answer

    def audit(word):
        stats['cases'] += 1
        mandatory = word[:2]*8+word+word[2:5]*5
        assert Counter(mandatory)==Counter(word[x] for x in parts[3]+[p for p in parts[0] if p<2])
        f = Counter(word)
        doubles = {a for a,b in zip(word,word[1:]) if a==b}
        free = len(f)+len(doubles)
        always = {x for x in alphabet if f[x]<=1 or (x in doubles and f[x]==2)}
        ds = sorted(doubles-always)
        for k in range(len(ds)+1):
            # Charge k types at the clip, the others at their pooled counts.
            need = 61-free+k
            # At least floor(need*3081/101)+1 units are spent.
            room = 1026-need*3081//101
            if room<0:
                break
            for paid in itertools.combinations(ds,k):
                mask = frozenset(always.union(ds).difference(paid))
                fixed = sum(mandatory.count(x) for x in mask)
                if fixed<=room:
                    stats['queries'] += 1
                    if fixed+lower(mask)<=room:
                        stats['uncertified'] += 1
                        break

    if prior['survivors']:
        assert replay(text,audit)==prior
    stats['masks'] = lower.cache_info().currsize
    return stats


def main():
    before = time.perf_counter()
    first = json.loads((OUT/'short_replay.json').read_text())
    reference = json.loads((OUT/'waste.json').read_text())
    out = {}
    for lang in LANG:
        rows = out[lang] = []
        for i,t in enumerate(book(lang)[0]):
            prior = first[lang][i]
            assert reference[lang][i]['raw']==prior['survivors']
            r = verify(t,prior)
            rows.append(r)
            if r['cases']:
                print(lang,i+1,r,flush=True)
    out['seconds'] = time.perf_counter()-before
    (OUT/'waste_replay.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
